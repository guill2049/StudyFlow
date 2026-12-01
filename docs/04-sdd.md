# SDD — Documento de Design de Software (Software Design Document)

Este SDD descreve **como o software é organizado internamente**: módulos, contratos de dados, prompts, componentes visuais e decisões de design. Os requisitos funcionais e não funcionais do produto estão no [PRD](./02-prd.md); a visão de componentes, integrações e implantação está no [Documento de Arquitetura](./03-arquitetura.md).

**Versão do Documento:** 1.0  
**Data:** 01/12/2026  
**Sistema:** StudyFlow  

---

## 1. Propósito do Documento

Este SDD descreve o design interno do **StudyFlow** com base nos arquivos atuais (`app.py`, `db.py`, `ai.py`, `.streamlit/config.toml`), detalhando módulos, assinaturas, contratos de dados, engenharia de prompts, sistema visual e diretrizes de design para as **Etapas 2 e 3**.

A solução de IA é **generativa (GenAI)**: o LLM produz um plano textual estruturado condicionado pelos dados da atividade e pelo prompt de sistema. Não há um classificador treinado ou uma etapa de classificação como mecanismo de geração. O código da aplicação faz validação estrutural com Pydantic e calcula deterministicamente o tempo total.

---

## 2. Estrutura de Módulos

```text
StudyFlow/
├── app.py                   # Interface Streamlit, CSS/SVG, estado de sessão e roteamento
├── db.py                    # Persistência SQLite, validações de domínio e migrações
├── ai.py                    # Cliente LLM (Groq/OpenAI), schemas Pydantic e Langfuse
├── .streamlit/config.toml   # Tema base claro e paleta primária do Streamlit
├── .env.example             # Contrato de variáveis de ambiente
└── requirements.txt         # Dependências (streamlit, openai, python-dotenv, pydantic, langfuse)
```

---

## 3. Design Detalhado dos Módulos (`v1.0`)

### 3.1 Módulo `db.py` — Camada de Persistência

- **Banco:** `studyflow.db` na raiz do projeto (`DB_PATH`).
- **Gerenciador de conexão `conectar()`:** abre conexão `sqlite3.connect` com `row_factory = sqlite3.Row`, habilita `PRAGMA foreign_keys = ON`, realiza `commit()` ao fim do bloco e fecha a conexão em `finally`.
- **Inicialização e migração (`inicializar()`, `_migrar(conn)`):** cria tabelas `atividades` e `planos` se não existirem e verifica via `PRAGMA table_info(atividades)` se a coluna `concluida_em` existe, aplicando `ALTER TABLE` de forma idempotente.

#### Interfaces Públicas de `db.py`

| Função | Assinatura / Retorno | Responsabilidade e Regras |
|---|---|---|
| `inicializar()` | `-> None` | Cria schema inicial e executa `_migrar(conn)`. |
| `criar_atividade(nome, descricao, prazo, dificuldade)` | `-> int` | Faz `strip()`, valida tamanho (`nome` 3–80, `descricao` 10–1000), valida data ISO (`>= date.today()`) e `dificuldade in DIFICULDADES`, insere e retorna `lastrowid`. |
| `listar_atividades()` | `-> list[dict]` | Ordena por `concluida_em IS NOT NULL`, `prazo ASC`, `id DESC`. |
| `obter_atividade(atividade_id)` | `-> dict \| None` | Busca uma atividade específica pelo `id`. |
| `excluir_atividade(atividade_id)` | `-> bool` | Remove atividade (`ON DELETE CASCADE` apaga planos vinculados). |
| `concluir_atividade(atividade_id)` | `-> bool` | Preenche `concluida_em` com `datetime('now', 'localtime')` se ainda nula. |
| `reabrir_atividade(atividade_id)` | `-> bool` | Limpa `concluida_em` (`NULL`) se concluída. |
| `salvar_plano(atividade_id, conteudo_json, modelo)` | `-> int` | Insere JSON do plano e nome do modelo na tabela `planos`. |
| `listar_planos()` | `-> list[dict]` | Faz `JOIN` com `atividades` retornando `id, atividade_id, atividade, conteudo, modelo, criado_em` em ordem decrescente de `id`. |
| `atividade_tem_plano(atividade_id)` | `-> bool` | Consulta existência (`SELECT 1 ... LIMIT 1`) para bloquear duplicidade na v1.0. |

---

### 3.2 Módulo `ai.py` — Orquestração de IA e Contratos

#### Configuração de Ambiente
- `LLM_API_KEY`: chave obrigatória (dispara `ErroIA` se vazia).
- `LLM_BASE_URL`: padrão `https://api.groq.com/openai/v1`.
- `LLM_MODEL`: padrão `openai/gpt-oss-20b`.
- `MAX_TENTATIVAS`: `2`.
- `LANGFUSE_ATIVO`: booleano derivado da presença de `LANGFUSE_PUBLIC_KEY` e `LANGFUSE_SECRET_KEY`.

#### Modelos Pydantic Atuais (`v1.0`)

```python
class Etapa(BaseModel):
    titulo: str
    objetivo: str
    descricao: str
    subtarefas: list[str] # 2 a 4 ações observáveis
    metodo_sugerido: str
    criterio_conclusao: str
    recursos_sugeridos: list[str] # Fontes, seções ou termos de busca; sem URL inventada
    tempo_estimado_min: int = Field(ge=5, description="Tempo da etapa em minutos")

class Plano(BaseModel):
    analise: str
    prioridade: Literal["Baixa", "Média", "Alta"]
    justificativa_prioridade: str
    carga_diaria_sugerida: str
    etapas: list[Etapa] = Field(min_length=3, max_length=8)
    recomendacoes: list[str] = Field(min_length=2, max_length=4)

    @property
    def tempo_total_min(self) -> int:
        return sum(e.tempo_estimado_min for e in self.etapas)
```

#### Estratégia de Prompt e Chamada
1. `_montar_mensagens(atividade)` calcula `dias = (date.fromisoformat(atividade["prazo"]) - date.today()).days` e injeta situação textual (`vencido há X dia(s)`, `vence hoje`, `faltam X dia(s)`).
2. `SYSTEM_PROMPT` instrui o modelo a responder exclusivamente JSON válido em português do Brasil, definindo 3–8 etapas concluíveis em uma sessão, coerência com dificuldade/prazo, redução de escopo quando o prazo for curto e ações/recursos específicos por etapa. O prompt proíbe inventar URLs, títulos, capítulos ou páginas; quando não houver referência exata, pede termos de busca e tipos de fonte.
3. `_chamar_modelo(...)` utiliza `temperature=0.3`, `max_completion_tokens=4000`, tenta `response_format={"type": "json_schema", ...}` e faz fallback para `{"type": "json_object"}` em caso de `openai.BadRequestError`.
4. `_extrair_json(texto)` remove eventuais cercas Markdown (```` ```json ````).
5. Em falha de `JSONDecodeError` ou `ValidationError`, reenvia o histórico com instrução corretiva até `MAX_TENTATIVAS`.

O prompt efetivamente usado está em `SYSTEM_PROMPT` em `ai.py`; ele define o papel de planejamento acadêmico, formato JSON, idioma, quantidade de etapas e recomendações, e orienta a considerar prazo e dificuldade. Para cada etapa, o schema atual também exige objetivo, passo a passo, subtarefas, método, critério de conclusão e recursos/termos de busca. O conteúdo integral e sua evolução devem permanecer rastreáveis no código ou no histórico de versões do repositório.

---

### 3.3 Módulo `app.py` — Interface e Experiência do Usuário

#### Roteamento e Estado (`st.session_state`)
- Navegação lateral via `st.radio` em `PAGINAS = {"Painel": "dashboard", "Atividades": "checklist", "Histórico": "history"}`.
- Chaves de sessão utilizadas:
  - `pagina`: página ativa.
  - `plano_atual`: cache temporário do último plano gerado para exibição imediata no topo de `Atividades`.
  - `mensagem_plano_gerado`: flag de feedback pós-`st.rerun()`.
  - `confirmar_exclusao`: `id` da atividade aguardando confirmação em dois passos.
  - `atividade_com_plano`: indicador caso já exista plano.

#### Componentes e Sanitização
- `h(texto)`: aplica `html.escape` e converte `\n` em `<br>`.
- `render(markup)`: remove indentação por linha para evitar que o parser Markdown trate HTML como bloco de código.
- `svg(nome, tamanho, cor)`: injeta ícones vetoriais inline (estilo Lucide) sem dependência externa.
- `exibir_plano(plano)`: renderiza KPIs (`Prioridade`, `Tempo estimado`), `Análise da atividade`, lista numerada de `Etapas de execução` e lista de `Recomendações`.

#### Design System (Tokens CSS)

| Token | Hex | Uso |
|---|---|---|
| `--sf-ink` | `#1f2e2e` | Texto principal e fundo da barra lateral |
| `--sf-surface` | `#e0ebeb` | Fundo de cartões e expanders |
| `--sf-accent` | `#75a3a3` | Cor primária de ação, destaque ativo e gráficos |
| `--sf-accent-dark` | `#3f6666` | Hover, foco e rótulos em destaque |
| `--sf-tint` | `#cadcdc` | Badges neutros, ícones de KPI e blocos de data |
| `--sf-mist` | `#f0f5f5` | Fundo geral da aplicação e campos de formulário |
| `--sf-line` | `#c2d4d4` | Bordas e divisores |
| `--sf-hot` / `--sf-warn` / `--sf-ok` | `#c93c41` / `#a56a00` / `#1a7f55` | Semântica de urgência/dificuldade/sucesso |

---

## 4. Design de Evolução — Etapa 2: Planos Mais Detalhados e Claros

Para atender à necessidade de **maior detalhamento e clareza dos planos**, o design prevê a extensão retrocompatível do contrato Pydantic em `ai.py` e da renderização em `app.py`:

### 4.1 Extensão do Schema Pydantic (`PlanoV2`)

```python
class EtapaDetalhada(BaseModel):
    titulo: str
    objetivo: str                 # O que o aluno deve dominar/produzir ao final da etapa
    descricao: str                # Passo a passo claro e direto da execução
    subtarefas: list[str]         # 2 a 4 micro-ações marcáveis em checklist
    metodo_sugerido: str          # Ex.: "Leitura ativa + resumo", "Pomodoro 25/5", "Prática guiada"
    criterio_conclusao: str       # Evidência objetiva de que a etapa foi concluída
    recursos_sugeridos: list[str] # Palavras-chave, tópicos ou tipos de material recomendados
    tempo_estimado_min: int = Field(ge=5)

class PlanoDetalhado(BaseModel):
    analise: str
    justificativa_prioridade: str # Explica por que é Baixa/Média/Alta (prazo x dificuldade)
    prioridade: Literal["Baixa", "Média", "Alta"]
    carga_diaria_sugerida: str    # Ex.: "45 min/dia pelos próximos 4 dias"
    etapas: list[EtapaDetalhada] = Field(min_length=3, max_length=8)
    dicas_execucao: list[str]     # Recomendações práticas contextualizadas
```

### 4.2 Compatibilidade Retroativa (`v1.0` + `v2.0`)
- Planos já salvos no SQLite no formato anterior continuam sendo lidos normalmente por `exibir_plano(plano)`; os campos novos são opcionais na renderização e aparecem quando disponíveis.
- Nova tabela `progresso_etapas` persistirá o estado de conclusão de cada etapa e de suas subtarefas.

---

## 5. Design de Evolução — Etapa 3: Maior Interação Usuário–IA

Para evoluir de geração *one-shot* para interação contínua, o design adiciona um **Assistente de Estudo Contextualizado**:

1. **Painel de Interação por Atividade (`st.chat_message` / `st.chat_input`):**
   - Ao abrir um plano (na página `Atividades` ou `Histórico`), o estudante acessa uma área de conversa onde a IA recebe como contexto do sistema: dados da atividade + JSON do plano atual + progresso das etapas + histórico recente da conversa (`mensagens_chat`).
2. **Ações Rápidas (One-Click Prompts):**
   - *"Explicar etapa X de forma simples"*
   - *"Adaptar plano para menos tempo hoje"*
   - *"Gerar 3 questões de revisão"*
   - *"Reorganizar etapas restantes"*
3. **Fluxo de Replanejamento Seguro:**
   - Quando o usuário solicita alteração estrutural do plano via chat ou botão de ajuste, a IA retorna um objeto `PlanoDetalhado` atualizado; a interface exibe um resumo das alterações e permite salvar como nova versão (`versao + 1`, `ativo = 1`), preservando o histórico anterior.

---

## 6. Decisões Arquiteturais (ADRs)

| ID | Decisão | Justificativa | Consequência / Trade-off |
|---|---|---|---|
| **ADR-01** | Uso de SQLite embarcado (`studyflow.db`) | Zero configuração para execução local e acadêmica, com suporte a transações e FK. | Exige migração para PostgreSQL caso haja múltiplos usuários concorrentes em nuvem. |
| **ADR-02** | Validação obrigatória com Pydantic + `json_schema` | Garante UI previsível sem quebra de parsing de texto livre de LLMs. | Requer fallback (`json_object`) e retry para modelos sem suporte nativo a schema estrito. |
| **ADR-03** | Gráficos e ícones via CSS/SVG inline | Evita dependências pesadas (Plotly/Altair) e mantém identidade visual exata independente do tema do navegador. | Gráficos customizados exigem manutenção manual de CSS em `app.py`. |
| **ADR-04** | Cálculo determinístico de `tempo_total_min` em Python | Modelos generativos frequentemente erram somas aritméticas simples. | Elimina inconsistência entre tempo total exibido e soma das etapas. |
