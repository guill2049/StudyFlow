# Documento de Arquitetura — StudyFlow

Este documento descreve **como os componentes técnicos se organizam e se comunicam**, incluindo dados, integrações, segurança e implantação. Os requisitos e comportamentos esperados do produto estão no [PRD](./02-prd.md), e os contratos e detalhes internos dos módulos estão no [SDD](./04-sdd.md).

**Versão do Documento:** 1.0  
**Data:** 01/12/2026  
**Escopo:** Aplicação local e implantação atual no Streamlit Community Cloud; evoluções futuras

---

## 1. Visão Arquitetural

O **StudyFlow** adota uma arquitetura **monolítica modular em 3 camadas**, executada em processo único Python com interface reativa via **Streamlit**, persistência embarcada em **SQLite** e integração com provedores de **LLM compatíveis com a API OpenAI** (Groq por padrão), instrumentada opcionalmente pelo **Langfuse**.

A capacidade de IA escolhida é **GenAI**: um LLM gera texto novo (o plano de estudo) a partir dos dados da atividade e de um prompt. Classificação não é usada para gerar o plano. Validações de campos, regras de prioridade e cálculos determinísticos são responsabilidades complementares da aplicação.

Essa escolha prioriza simplicidade operacional, zero infraestrutura externa obrigatória de banco de dados e separação clara de responsabilidades entre apresentação, persistência e inteligência artificial.

A aplicação está publicada em [studyflow-ai-app.streamlit.app](https://studyflow-ai-app.streamlit.app/). O contêiner hospedado ainda usa `studyflow.db` local. O Streamlit Community Cloud não garante persistência dos arquivos locais; os dados devem ser tratados como sujeitos a perda até a migração para armazenamento externo persistente.

```mermaid
flowchart LR
    User["Estudante (Navegador)"] -->|HTTP / WebSocket| App["Camada de Apresentação<br/>app.py (Streamlit + CSS/SVG)"]
    App -->|Chamadas de domínio| DB["Camada de Persistência<br/>db.py (SQLite + Migrações)"]
    App -->|Orquestração de IA| AI["Camada de Inteligência<br/>ai.py (Pydantic + Prompts)"]
    DB -->|SQL parametrizado| SQLite[("studyflow.db")]
    AI -->|HTTPS / Chat Completions| LLM["Provedor LLM<br/>(Groq API / OpenAI-compatível)"]
    AI -.->|Telemetria opcional| LF["Langfuse<br/>(Traces, Tokens, Latência)"]
```

---

## 2. Stack Tecnológica

| Camada | Tecnologia | Papel na Arquitetura |
|---|---|---|
| **Runtime** | Python 3.12 | Linguagem base da aplicação e tipagem estática com `from __future__ import annotations`. |
| **Frontend / App Server** | Streamlit | Renderização reativa das páginas (`Painel`, `Atividades`, `Histórico`), gerenciamento de estado (`st.session_state`) e formulários. |
| **Estilização** | CSS3 + SVG inline + Google Fonts | Design System customizado (`Plus Jakarta Sans`, paleta mineral `#1f2e2e` / `#75a3a3` / `#e0ebeb` / `#f0f5f5`) e gráficos puros em CSS (`conic-gradient`, barras flexbox). |
| **Persistência** | SQLite3 (`sqlite3` stdlib) | Armazenamento relacional local com integridade referencial (`PRAGMA foreign_keys = ON`) e migração incremental automática. |
| **Validação e Contratos** | Pydantic (`BaseModel`, `Field`) | Definição e validação estrita do schema JSON retornado pela IA (`Plano`, `Etapa`). |
| **Cliente LLM** | `openai` SDK | Comunicação padronizada com Groq (`https://api.groq.com/openai/v1`) ou outro provedor OpenAI-compatível. |
| **Observabilidade** | Langfuse (`langfuse.openai`) | Cliente instrumentado quando as chaves pública e secreta estão configuradas; a chamada recebe nome e metadados (`atividade_id`, `dificuldade`), e a aplicação tenta descarregar os eventos ao final. |
| **Configuração** | `python-dotenv` local; Secrets do Community Cloud em produção | Configuração local pelo `.env`; segredos da implantação devem ficar nas configurações do app, nunca no repositório. O código usa variáveis de ambiente (`os.getenv`), portanto a disponibilidade das chaves no ambiente Cloud deve ser confirmada. |

---

## 3. Fluxo de Execução e Sequência da Geração de Plano

A interação principal de geração de plano na versão atual coleta preferências opcionais após o cadastro e antes da chamada ao LLM:

```mermaid
sequenceDiagram
    actor U as Estudante
    participant UI as app.py (Streamlit)
    participant DB as db.py (SQLite)
    participant AI as ai.py (Orquestrador)
    participant LLM as Groq API
    participant LF as Langfuse

    U->>UI: Cadastra atividade
    UI-->>U: Pergunta preferências (opcional)
    U->>UI: Responde ou escolhe pular
    UI->>DB: atividade_tem_plano(atividade_id)
    DB-->>UI: False
    UI->>AI: gerar_plano(atividade, preferencias)
AI->>AI: Calcula dias até prazo e monta mensagens com preferências
    loop Até MAX_TENTATIVAS (2)
        AI->>LLM: chat.completions.create(response_format=json_schema)
        alt Modelo não suporta json_schema
            LLM-->>AI: BadRequestError
            AI->>LLM: Fallback response_format=json_object
        end
        LLM-->>AI: Resposta JSON
        AI->>AI: Plano.model_validate(json)
    end
    AI-->>LF: flush() (se LANGFUSE_ATIVO)
    AI-->>UI: (Plano, LLM_MODEL)
    UI->>DB: salvar_plano(atividade_id, json, modelo)
    DB-->>UI: plano_id
    UI->>UI: Salva plano_atual em session_state + st.rerun()
    UI-->>U: Exibe plano no topo da página Atividades
```

---

## 4. Arquitetura de Dados (Modelo Entidade-Relacionamento)

### 4.1 Modelo Atual (`v1.0`)

Atualmente o banco `studyflow.db` contém as tabelas `usuarios`, `atividades`, `planos` e `tentativas_login`, gerenciadas por `db.inicializar()` e `_migrar()`:

```mermaid
erDiagram
    USUARIOS ||--o{ ATIVIDADES : "possui"
    ATIVIDADES ||--o{ PLANOS : "possui"
    USUARIOS {
        INTEGER id PK
        TEXT email "UNIQUE"
        TEXT nome
        TEXT senha_hash "PBKDF2-SHA256"
        TEXT criado_em
    }
    ATIVIDADES {
        INTEGER id PK
        INTEGER usuario_id FK
        TEXT nome "NOT NULL (3..80 chars)"
        TEXT descricao "NOT NULL (10..1000 chars)"
        TEXT prazo "NOT NULL (YYYY-MM-DD)"
        TEXT dificuldade "CHECK (Fácil|Média|Difícil)"
        TEXT criada_em "DEFAULT datetime localtime"
        TEXT concluida_em "NULL ou timestamp"
    }
    PLANOS {
        INTEGER id PK
        INTEGER atividade_id FK "ON DELETE CASCADE"
        TEXT conteudo "JSON serializado do Plano"
        TEXT modelo "Identificador do LLM"
        TEXT criado_em "DEFAULT datetime localtime"
    }
```

> **Nota arquitetural:** Embora o schema relacional permita `1:N` entre `atividades` e `planos`, a regra atual da interface (`app.py` + `db.atividade_tem_plano`) restringe a criação a 1 plano por atividade na `v1.0`. Isso já deixa o banco pronto para **versionamento de planos** na `v2.0`.

> **Migração de propriedade:** ao adicionar `usuario_id` a um banco legado, atividades e planos sem proprietário identificável são apagados para evitar atribuição indevida a uma conta. O app exige autenticação e filtra consultas e mutações pelo usuário autenticado.

### 4.2 Evolução do Modelo de Dados (`v2.0` — Etapas 2 e 3)

Para suportar **detalhamento interativo por etapa** (Etapa 2) e **conversação usuário–IA** (Etapa 3) sem quebrar compatibilidade com planos antigos da `v1.0`, a evolução recomendada é:

```mermaid
erDiagram
    ATIVIDADES ||--o{ PLANOS : "gera versões"
    ATIVIDADES ||--o{ MENSAGENS_CHAT : "possui histórico"
    PLANOS ||--o{ PROGRESSO_ETAPAS : "acompanha"
    ATIVIDADES {
        INTEGER id PK
        TEXT nome
        TEXT descricao
        TEXT prazo
        TEXT dificuldade
        TEXT criada_em
        TEXT concluida_em
    }
    PLANOS {
        INTEGER id PK
        INTEGER atividade_id FK
        INTEGER versao "DEFAULT 1"
        TEXT conteudo "JSON v1 ou v2"
        TEXT modelo
        INTEGER ativo "1 = plano vigente"
        TEXT criado_em
    }
    PROGRESSO_ETAPAS {
        INTEGER id PK
        INTEGER plano_id FK "ON DELETE CASCADE"
        INTEGER indice_etapa "1..N"
        TEXT subtarefas_concluidas "JSON array de índices"
        INTEGER concluida "0 ou 1"
        TEXT atualizada_em
    }
    MENSAGENS_CHAT {
        INTEGER id PK
        INTEGER atividade_id FK "ON DELETE CASCADE"
        INTEGER plano_id FK "Opcional (ON DELETE SET NULL)"
        TEXT papel "user | assistant"
        TEXT conteudo
        TEXT tipo_interacao "duvida | ajuste | explicacao"
        TEXT criado_em
    }
```

---

## 5. Observabilidade, Segurança e Resiliência

### 5.1 Observabilidade (Langfuse)
- Ativada dinamicamente quando `LANGFUSE_PUBLIC_KEY` e `LANGFUSE_SECRET_KEY` estão presentes no ambiente.
- Utiliza `langfuse.openai.OpenAI` como substituto do cliente oficial quando a configuração está ativa; sem as chaves, utiliza `openai.OpenAI` diretamente.
- Envia `name="studyflow-gerar-plano"` e `metadata={"atividade_id", "dificuldade"}`.
- Executa `get_client().flush()` dentro de bloco `finally`; exceções durante esse descarregamento são capturadas e ignoradas. Isso protege contra falha no `flush`, mas não comprova que qualquer falha da instrumentação durante a chamada ao LLM será isolada. A tolerância ponta a ponta deve ser verificada antes de afirmar que toda indisponibilidade do Langfuse é inofensiva.
- **Evolução v2.0:** Adicionar traces específicos para chat (`studyflow-chat-tutor`) e replanejamento (`studyflow-replanejar`), agrupando interações por `session_id = f"atividade-{id}"`.

### 5.2 Segurança
- **Credenciais:** Isoladas em `.env` (`.gitignore`), nunca versionadas.
- **Prevenção de XSS:** Todo conteúdo textual vindo do usuário ou do LLM inserido em HTML customizado (`st.markdown(..., unsafe_allow_html=True)`) é sanitizado pela função `h(texto)` usando `html.escape`.
- **Prevenção de SQL Injection:** 100% das operações em `db.py` utilizam placeholders `?`.
- **Validação de Entrada e Saída:** Regras de tamanho/data aplicadas na UI (`app.py`) e na camada de dados (`db.py`); saída do LLM validada por `Pydantic`.

### 5.3 Resiliência de Integração com IA
- Tratamento explícito de erros da SDK OpenAI (`AuthenticationError`, `RateLimitError`, `APIConnectionError`, `APIError`), traduzidos em `ErroIA` com mensagens amigáveis ao usuário.
- Retry automático com feedback corretivo caso o LLM retorne JSON malformado ou fora do schema Pydantic (`MAX_TENTATIVAS = 2`).
- Fallback automático de `json_schema` para `json_object` em modelos que não suportam *Structured Outputs* estritos.

---

## 6. Estratégia de Evolução e Implantação

1. **Implantação atual:** Streamlit Community Cloud; manter segredos nas configurações do app e validar a disponibilidade das variáveis de ambiente usadas pela integração LLM.
2. **Próxima evolução operacional:** substituir o arquivo SQLite local por banco persistente (por exemplo, PostgreSQL gerenciado) antes de depender do Cloud para retenção duradoura de contas, atividades e planos.
3. **Evoluções de produto:** implementar progresso por etapa, chat contínuo e replanejamento conforme PRD; hospedagem já está ativa.
