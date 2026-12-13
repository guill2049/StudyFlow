"""Camada de persistência do StudyFlow (SQLite local)."""
import sqlite3
import hashlib
import hmac
import secrets
from datetime import timedelta
from contextlib import contextmanager
from pathlib import Path
from datetime import date, datetime

DB_PATH = Path(__file__).parent / "studyflow.db"
DIFICULDADES = ("Fácil", "Média", "Difícil")
ITERACOES_SENHA = 600_000
MAX_TENTATIVAS_LOGIN = 5
JANELA_LOGIN_MINUTOS = 15


@contextmanager
def conectar():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()


def _migrar(conn):
    """Adiciona colunas novas em bancos criados por versões anteriores."""
    colunas = {r["name"] for r in conn.execute("PRAGMA table_info(atividades)")}
    if "concluida_em" not in colunas:
        conn.execute("ALTER TABLE atividades ADD COLUMN concluida_em TEXT")
    if "usuario_id" not in colunas:
        # Registros legados não têm dono recuperável; não podem ser associados com segurança.
        conn.execute("DELETE FROM planos")
        conn.execute("DELETE FROM atividades")
        conn.execute(
            "ALTER TABLE atividades ADD COLUMN usuario_id INTEGER "
            "REFERENCES usuarios(id) ON DELETE CASCADE"
        )
    colunas_planos = {r["name"] for r in conn.execute("PRAGMA table_info(planos)")}
    if "vigente" not in colunas_planos:
        # A versão de maior ID é a mais recente; as demais ficam no histórico como obsoletas.
        conn.execute("ALTER TABLE planos ADD COLUMN vigente INTEGER NOT NULL DEFAULT 1")
        conn.execute(
            "UPDATE planos SET vigente = 0 WHERE id NOT IN "
            "(SELECT MAX(id) FROM planos GROUP BY atividade_id)"
        )
    conn.executescript(
        """
        CREATE INDEX IF NOT EXISTS idx_atividades_usuario
            ON atividades(usuario_id);
        CREATE TRIGGER IF NOT EXISTS atividades_usuario_obrigatorio_insert
        BEFORE INSERT ON atividades WHEN NEW.usuario_id IS NULL
        BEGIN SELECT RAISE(ABORT, 'usuario_id é obrigatório'); END;
        CREATE TRIGGER IF NOT EXISTS atividades_usuario_obrigatorio_update
        BEFORE UPDATE OF usuario_id ON atividades WHEN NEW.usuario_id IS NULL
        BEGIN SELECT RAISE(ABORT, 'usuario_id é obrigatório'); END;
        """
    )


def inicializar():
    """Cria as tabelas caso ainda não existam."""
    with conectar() as conn:
        conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS atividades (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                descricao TEXT NOT NULL,
                prazo TEXT NOT NULL,
                dificuldade TEXT NOT NULL
                    CHECK (dificuldade IN ('Fácil', 'Média', 'Difícil')),
                criada_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime')),
                concluida_em TEXT
            );

            CREATE TABLE IF NOT EXISTS planos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                atividade_id INTEGER NOT NULL
                    REFERENCES atividades(id) ON DELETE CASCADE,
                conteudo TEXT NOT NULL,
                modelo TEXT,
                criado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
            );

            CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                email TEXT NOT NULL UNIQUE COLLATE NOCASE,
                nome TEXT NOT NULL,
                senha_hash TEXT NOT NULL,
                criado_em TEXT NOT NULL DEFAULT (datetime('now', 'localtime'))
            );

            CREATE TABLE IF NOT EXISTS tentativas_login (
                email TEXT NOT NULL,
                tentativa_em TEXT NOT NULL DEFAULT (datetime('now'))
            );
            """
        )
        _migrar(conn)


def _hash_senha(senha: str, salt: bytes | None = None) -> str:
    salt = salt or secrets.token_bytes(16)
    derivada = hashlib.pbkdf2_hmac("sha256", senha.encode("utf-8"), salt, ITERACOES_SENHA)
    return f"pbkdf2_sha256${ITERACOES_SENHA}${salt.hex()}${derivada.hex()}"


def criar_usuario(nome: str, email: str, senha: str) -> int:
    nome = nome.strip()
    email = email.strip().lower()
    if len(nome) < 2:
        raise ValueError("Informe um nome com pelo menos 2 caracteres.")
    if "@" not in email or "." not in email.rsplit("@", 1)[-1]:
        raise ValueError("Informe um e-mail válido.")
    if len(senha) < 10:
        raise ValueError("A senha deve ter pelo menos 10 caracteres.")
    try:
        with conectar() as conn:
            cur = conn.execute(
                "INSERT INTO usuarios (nome, email, senha_hash) VALUES (?, ?, ?)",
                (nome, email, _hash_senha(senha)),
            )
            return cur.lastrowid
    except sqlite3.IntegrityError as erro:
        raise ValueError("Já existe uma conta com esse e-mail.") from erro


def autenticar_usuario(email: str, senha: str) -> dict | None:
    email = email.strip().lower()
    with conectar() as conn:
        conn.execute("BEGIN IMMEDIATE")
        conn.execute(
            "DELETE FROM tentativas_login WHERE tentativa_em < datetime('now', ?)",
            (f"-{JANELA_LOGIN_MINUTOS} minutes",),
        )
        tentativas = conn.execute(
            "SELECT COUNT(*) FROM tentativas_login WHERE email = ?", (email,)
        ).fetchone()[0]
        if tentativas >= MAX_TENTATIVAS_LOGIN:
            return {"bloqueado": True, "minutos": JANELA_LOGIN_MINUTOS}
        row = conn.execute(
            "SELECT id, nome, email, senha_hash FROM usuarios WHERE email = ? COLLATE NOCASE",
            (email,),
        ).fetchone()
        valido = False
        if row:
            algoritmo, iteracoes, salt_hex, hash_esperado = row["senha_hash"].split("$", 3)
            if algoritmo == "pbkdf2_sha256":
                hash_atual = hashlib.pbkdf2_hmac(
                    "sha256", senha.encode("utf-8"), bytes.fromhex(salt_hex), int(iteracoes)
                ).hex()
                valido = hmac.compare_digest(hash_atual, hash_esperado)
        if valido:
            conn.execute("DELETE FROM tentativas_login WHERE email = ?", (email,))
            return {"id": row["id"], "nome": row["nome"], "email": row["email"]}
        conn.execute("INSERT INTO tentativas_login (email) VALUES (?)", (email,))
        return None


def excluir_usuario(usuario_id: int, senha: str) -> str:
    """Exclui uma conta após validar a senha e remove tentativas de login associadas."""
    with conectar() as conn:
        # Serializa tentativas e exclusão para não validar a senha contra um estado concorrente.
        conn.execute("BEGIN IMMEDIATE")
        row = conn.execute(
            "SELECT email, senha_hash FROM usuarios WHERE id = ?", (usuario_id,)
        ).fetchone()
        if not row:
            return "not_found"

        email = row["email"]
        conn.execute(
            "DELETE FROM tentativas_login WHERE tentativa_em < datetime('now', ?)",
            (f"-{JANELA_LOGIN_MINUTOS} minutes",),
        )
        tentativas = conn.execute(
            "SELECT COUNT(*) FROM tentativas_login WHERE email = ?", (email,)
        ).fetchone()[0]
        if tentativas >= MAX_TENTATIVAS_LOGIN:
            return "blocked"

        valido = False
        try:
            algoritmo, iteracoes, salt_hex, hash_esperado = row["senha_hash"].split("$", 3)
            if algoritmo == "pbkdf2_sha256":
                hash_atual = hashlib.pbkdf2_hmac(
                    "sha256", senha.encode("utf-8"), bytes.fromhex(salt_hex), int(iteracoes)
                ).hex()
                valido = hmac.compare_digest(hash_atual, hash_esperado)
        except (AttributeError, TypeError, ValueError):
            valido = False

        if not valido:
            conn.execute("INSERT INTO tentativas_login (email) VALUES (?)", (email,))
            return "invalid_password"

        # Chaves estrangeiras com ON DELETE CASCADE removem atividades e planos nesta transação.
        conn.execute("DELETE FROM usuarios WHERE id = ?", (usuario_id,))
        conn.execute("DELETE FROM tentativas_login WHERE email = ?", (email,))
        return "deleted"


# ---------- Atividades (RF01, RF02) ----------

def criar_atividade(usuario_id: int, nome: str, descricao: str, prazo: str, dificuldade: str) -> int:
    # ---------- Validação dos campos ----------

    nome = nome.strip()
    descricao = descricao.strip()

    if not nome and not descricao:
        raise ValueError("Preencha os campos de nome e descrição.")

    if not nome:
        raise ValueError("O nome da atividade é obrigatório.")

    if not descricao:
        raise ValueError("A descrição da atividade é obrigatória.")

    if len(nome) < 3:
        raise ValueError("O nome deve possuir pelo menos 3 caracteres.")

    if len(nome) > 80:
        raise ValueError("O nome não pode ultrapassar 80 caracteres.")

    if len(descricao) < 10:
        raise ValueError("A descrição deve possuir pelo menos 10 caracteres.")

    if len(descricao) > 1000:
        raise ValueError("A descrição não pode ultrapassar 1000 caracteres.")

    # ---------- Validação do prazo ----------

    try:
        prazo_validade = date.fromisoformat(prazo)
    except (ValueError, TypeError):
        raise ValueError("O prazo informado é inválido.")

    if prazo_validade < date.today():
        raise ValueError("O prazo não pode ser anterior à data atual.")

    # ---------- Validação da dificuldade ----------

    if dificuldade not in DIFICULDADES:
        raise ValueError("A dificuldade informada é inválida.")

    # ---------- Inserção no banco ----------

    with conectar() as conn:
        cur = conn.execute(
            "INSERT INTO atividades (usuario_id, nome, descricao, prazo, dificuldade) "
            "VALUES (?, ?, ?, ?, ?)",
            (usuario_id, nome, descricao, prazo, dificuldade),
        )

        return cur.lastrowid


def listar_atividades(usuario_id: int) -> list[dict]:
    with conectar() as conn:
        rows = conn.execute(
            "SELECT * FROM atividades WHERE usuario_id = ? "
            "ORDER BY concluida_em IS NOT NULL, prazo ASC, id DESC", (usuario_id,)
        ).fetchall()
    return [dict(r) for r in rows]


def obter_atividade(atividade_id: int, usuario_id: int) -> dict | None:
    with conectar() as conn:
        row = conn.execute(
            "SELECT * FROM atividades WHERE id = ? AND usuario_id = ?", (atividade_id, usuario_id)
        ).fetchone()
    return dict(row) if row else None


def atualizar_atividade(
    atividade_id: int,
    usuario_id: int,
    nome: str,
    descricao: str,
    prazo: str,
    dificuldade: str,
) -> bool:
    """Atualiza uma atividade e marca seus planos anteriores como desatualizados."""
    nome = nome.strip()
    descricao = descricao.strip()
    if len(nome) < 3:
        raise ValueError("O nome deve possuir pelo menos 3 caracteres.")
    if len(nome) > 80:
        raise ValueError("O nome não pode ultrapassar 80 caracteres.")
    if len(descricao) < 10:
        raise ValueError("A descrição deve possuir pelo menos 10 caracteres.")
    if len(descricao) > 1000:
        raise ValueError("A descrição não pode ultrapassar 1000 caracteres.")
    try:
        date.fromisoformat(prazo)
    except (ValueError, TypeError):
        raise ValueError("O prazo informado é inválido.")
    if dificuldade not in DIFICULDADES:
        raise ValueError("A dificuldade informada é inválida.")

    with conectar() as conn:
        atual = conn.execute(
            "SELECT nome, descricao, prazo, dificuldade FROM atividades "
            "WHERE id = ? AND usuario_id = ?",
            (atividade_id, usuario_id),
        ).fetchone()
        if not atual:
            return False

        novos_valores = (nome, descricao, prazo, dificuldade)
        if tuple(atual) == novos_valores:
            return True

        conn.execute(
            "UPDATE atividades SET nome = ?, descricao = ?, prazo = ?, dificuldade = ? "
            "WHERE id = ? AND usuario_id = ?",
            (*novos_valores, atividade_id, usuario_id),
        )
        # Qualquer mudança pode invalidar o plano; versões antigas permanecem consultáveis.
        conn.execute(
            "UPDATE planos SET vigente = 0 WHERE atividade_id = ?",
            (atividade_id,),
        )
        return True


def excluir_atividade(atividade_id: int, usuario_id: int) -> bool:
    with conectar() as conn:
        cur = conn.execute(
            "DELETE FROM atividades WHERE id = ? AND usuario_id = ?",
            (atividade_id, usuario_id)
        )

        return cur.rowcount > 0


def concluir_atividade(atividade_id: int, usuario_id: int) -> bool:
    with conectar() as conn:
        cur = conn.execute(
            "UPDATE atividades SET concluida_em = datetime('now', 'localtime') "
            "WHERE id = ? AND usuario_id = ? AND concluida_em IS NULL",
            (atividade_id, usuario_id),
        )
        return cur.rowcount > 0


def reabrir_atividade(atividade_id: int, usuario_id: int) -> bool:
    with conectar() as conn:
        cur = conn.execute(
            "UPDATE atividades SET concluida_em = NULL "
            "WHERE id = ? AND usuario_id = ? AND concluida_em IS NOT NULL",
            (atividade_id, usuario_id),
        )
        return cur.rowcount > 0


# ---------- Planos (RF05, RF06) ----------

def salvar_plano(atividade_id: int, usuario_id: int, conteudo_json: str, modelo: str | None = None) -> int:
    with conectar() as conn:
        if not conn.execute(
            "SELECT 1 FROM atividades WHERE id = ? AND usuario_id = ?", (atividade_id, usuario_id)
        ).fetchone():
            raise ValueError("Atividade não encontrada para esta conta.")
        # Cada atividade tem uma única versão vigente; a anterior continua no histórico.
        conn.execute("UPDATE planos SET vigente = 0 WHERE atividade_id = ?", (atividade_id,))
        cur = conn.execute(
            "INSERT INTO planos (atividade_id, conteudo, modelo, vigente) VALUES (?, ?, ?, 1)",
            (atividade_id, conteudo_json, modelo),
        )
        return cur.lastrowid


def listar_planos(usuario_id: int) -> list[dict]:
    with conectar() as conn:
        rows = conn.execute(
            """
            SELECT p.id, p.atividade_id, a.nome AS atividade, p.conteudo,
                   p.modelo, p.criado_em, p.vigente
            FROM planos p
            JOIN atividades a ON a.id = p.atividade_id
            WHERE a.usuario_id = ?
            ORDER BY p.id DESC
            """, (usuario_id,)
        ).fetchall()
    return [dict(r) for r in rows]


def atividade_tem_plano(atividade_id: int, usuario_id: int) -> bool:
    with conectar() as conn:
        resultado = conn.execute(
            """
            SELECT 1
            FROM planos
            JOIN atividades a ON a.id = planos.atividade_id
            WHERE planos.atividade_id = ? AND a.usuario_id = ?
            LIMIT 1
            """,
            (atividade_id, usuario_id)
        ).fetchone()

    return resultado is not None
