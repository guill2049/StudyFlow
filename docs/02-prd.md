# PRD — Documento de Requisitos do Produto (Product Requirements Document)

Este PRD registra **o que o StudyFlow deve oferecer**: objetivos do produto, escopo, requisitos funcionais e não funcionais e regras de negócio. O detalhamento dos módulos e contratos internos está no [SDD](./04-sdd.md); a estrutura técnica e as decisões de implantação estão no [Documento de Arquitetura](./03-arquitetura.md).

**Versão do Documento:** 1.0  
**Data:** 01/12/2026  
**Produto:** StudyFlow  
**Status:** versão local e publicada no Streamlit Community Cloud, com contas e isolamento por usuário | evoluções de progresso e chat planejadas

---

## 1. Visão Geral e Objetivos do Produto

O **StudyFlow** é uma aplicação web de organização acadêmica assistida por inteligência artificial. Seu propósito é ajudar estudantes a transformar atividades acadêmicas (provas, trabalhos, leituras e projetos) em planos de estudo práticos, com controle de prazos, acompanhamento de conclusão e histórico persistente.

### 1.1 Objetivos de Negócio e Produto
1. **Reduzir o atrito inicial de estudo** gerando roteiros estruturados em segundos a partir de poucos dados da atividade.
2. **Aumentar a previsibilidade de entregas** por meio de indicadores visuais de prazo, prioridade e tempo estimado.
3. **Personalizar e aprofundar o planejamento**, coletando preferências antes da geração e detalhando ações, recursos e critérios de conclusão; progresso por etapa e conversa contínua são evoluções futuras.

### 1.2 Abordagem de Inteligência Artificial

O produto adota **IA generativa (GenAI)** para transformar o contexto textual de cada atividade em um plano de estudo novo e estruturado. A implementação atual envia nome, descrição, prazo, dificuldade e preferências informadas pelo estudante a um modelo de linguagem (LLM), solicita uma resposta JSON e valida o resultado com Pydantic. Após o cadastro, uma pergunta inicial coleta preferências, com opção de pular; ainda não há perguntas adaptativas nem conversa contínua.

Um modelo de classificação não atende ao objetivo principal: ele poderia categorizar atividades ou atribuir rótulos, mas não produziria as etapas, descrições e recomendações personalizadas exigidas pelo produto. Regras determinísticas continuam adequadas para validações e cálculos, como validar campos e somar a duração das etapas; elas complementam a geração, sem substituí-la.

Na versão atual, a integração usa um endpoint compatível com a API OpenAI, com Groq como configuração padrão. O provedor e o modelo são configuráveis por variáveis de ambiente.

---

## 2. Escopo do Produto: Estado Atual (v1.0) vs. Evolução (v2.0)

| Módulo / Capacidade | Estado Atual (`v1.0` implementado) | Evolução Planejada (`v2.0` — Etapas 2 e 3) |
|---|---|---|
| **Contas e acesso** | Cadastro, login/logout, hash de senha, limite de tentativas, acesso às páginas protegido e dados filtrados por usuário. | Recuperação de senha e preparação específica para hospedagem, se necessárias. |
| **Gestão de Atividades** | Cadastro com nome, descrição, prazo e dificuldade (`Fácil`, `Média`, `Difícil`), listagem ordenada, conclusão/reabertura e exclusão com confirmação em cascata, sempre no escopo do usuário autenticado. | Edição de atividades existentes, filtros por status/dificuldade e contexto adicional opcional. |
| **Geração de Planos com GenAI** | Após cadastro, coleta opcional de preferências em uma pergunta inicial e gera plano detalhado via LLM, com saída JSON validada por Pydantic. | Conversa adaptativa para aprofundar preferências e ajustar planos posteriormente. |
| **Acompanhamento de Execução** | Conclusão no nível da atividade inteira (`concluida_em`). | Progresso granular por etapa do plano (marcar etapas concluídas, barra de progresso do plano). |
| **Interação Usuário–IA** | Uma pergunta inicial coleta preferências após o cadastro; o usuário pode responder ou pular. Não há histórico conversacional nem perguntas de acompanhamento. | Chat contextualizado por atividade/plano, ações rápidas e replanejamento versionado. |
| **Dashboard e Histórico** | KPIs (`Concluídas`, `Planos gerados`, `Prazos em 7 dias`, `Tempo planejado`), top 3 prazos, rosca de cobertura, barras dos últimos 7 dias, agenda e histórico com busca. | Indicadores de progresso das etapas e acesso rápido do Painel/Histórico para retomar a conversa com a IA. |

---

## 3. Requisitos Funcionais (RF)

### 3.1 Requisitos Implementados (`v1.0` e ajustes atuais)

Os códigos `RF01`, `RF02`, `RF05` e `RF06` preservam a rastreabilidade já adotada nos comentários do módulo `db.py`.

| ID | Requisito | Descrição Detalhada | Referência no Código |
|---|---|---|---|
| **RF01** | Cadastro de Atividade | Permitir cadastrar atividade com `nome` (3–80 chars), `descricao` (10–1000 chars), `prazo` (ISO `YYYY-MM-DD`, não anterior a hoje) e `dificuldade` (`Fácil`, `Média`, `Difícil`). | `db.criar_atividade`, `app.pagina_atividades` |
| **RF02** | Listagem, Conclusão e Exclusão de Atividades | Listar atividades ordenando pendentes por prazo crescente; permitir concluir (`concluida_em`), reabrir e excluir atividade após confirmação explícita do usuário. | `db.listar_atividades`, `db.concluir_atividade`, `db.reabrir_atividade`, `db.excluir_atividade` |
| **RF03** | Dashboard Acadêmico (Painel) | Exibir indicadores (`Concluídas`, `Planos gerados`, `Prazos em 7 dias`, `Tempo planejado`), cards dos 3 prazos mais próximos, gráfico de cobertura de planejamento, gráfico semanal de planos gerados e agenda futura. | `app.pagina_painel` |
| **RF04** | Geração de Plano com GenAI | Enviar dados da atividade, preferências opcionais e situação do prazo a um LLM (Groq/OpenAI-compatible), solicitar plano JSON detalhado e validar via Pydantic (3–8 etapas com objetivo, passo a passo, 2–4 subtarefas, método, critério de conclusão e 2–5 recursos/termos de busca, além de 2–4 recomendações; `tempo_total_min` calculado). | `ai.gerar_plano` |
| **RF07** | Plano Estruturado Detalhado | Gerar justificativa de prioridade e etapas com objetivo, passo a passo, subtarefas, método, critério de conclusão e recursos/termos de busca, sem inventar URLs ou referências. | `ai.Plano`, `ai.Etapa`, `app.exibir_plano` |
| **RF09** | Visualização Clara do Plano | Exibir tempo total, prioridade, justificativa, ritmo sugerido e detalhes hierarquizados das etapas. | `app.exibir_plano` |
| **RF15** | Coleta Inicial de Preferências | Após cadastrar atividade, apresentar pergunta sobre rotina, materiais e preferências; permitir responder ou pular. A resposta é usada na geração e não fica salva como histórico conversacional. | `app.pagina_atividades`, `ai.gerar_plano` |
| **RF16** | Cadastro e Autenticação | Permitir criar conta, entrar e sair; armazenar senha apenas como hash PBKDF2 e proteger as páginas de dados contra acesso sem sessão autenticada. | `db.criar_usuario`, `db.autenticar_usuario`, `app.dialogo_conta` |
| **RF17** | Isolamento e Limite de Login | Restringir operações de atividades e planos ao usuário autenticado e bloquear novas tentativas após cinco falhas por e-mail dentro de 15 minutos. | `db.py`, `app.py` |
| **RF05** | Persistência e Unicidade Inicial de Planos | Salvar plano serializado em JSON associado a `atividade_id` com modelo utilizado e timestamp; impedir geração duplicada quando a atividade já possui plano ou está concluída. | `db.salvar_plano`, `db.atividade_tem_plano` |
| **RF06** | Histórico e Consulta de Planos | Listar planos gerados com filtro textual por nome da atividade, exibindo modelo utilizado, data/hora e detalhamento completo do plano em expanders. | `db.listar_planos`, `app.pagina_historico` |

### 3.2 Requisitos Planejados — Etapa 2: Acompanhamento e Edição

| ID | Requisito | Descrição Detalhada |
|---|---|---|
| **RF08** | Progresso Interativo por Etapa | Permitir que o estudante marque e desmarque cada etapa/subtarefa do plano como concluída diretamente na interface, refletindo o percentual de avanço da atividade. |
| **RF10** | Edição de Atividade | Permitir editar nome, descrição, prazo e dificuldade de uma atividade cadastrada sem precisar excluí-la. |

### 3.3 Requisitos Planejados — Etapa 3: Maior Interação Usuário–IA (`v2.0`)

| ID | Requisito | Descrição Detalhada |
|---|---|---|
| **RF11** | Chat Contextualizado por Atividade/Plano | Disponibilizar interface de chat vinculada à atividade selecionada, onde a IA conhece a atividade, o plano vigente e o progresso atual para responder dúvidas de conteúdo ou estratégia. |
| **RF12** | Refinamento e Replanejamento Assistido | Permitir ao usuário solicitar ajustes no plano em linguagem natural ou por botões rápidos (ex.: *"Tenho só 1h hoje"*, *"Detalhar etapa 2"*, *"Deixar mais prático"*), gerando uma nova versão do plano com confirmação/substituição ou histórico de versões. |
| **RF13** | Ações Rápidas de Apoio ao Estudo | Oferecer botões contextuais por etapa para pedir à IA explicação simplificada, checklist de revisão ou questões de verificação sobre aquela etapa. |
| **RF14** | Persistência de Histórico Conversacional | Armazenar as mensagens entre usuário e IA por atividade/plano no SQLite, permitindo retomar a conversa em sessões futuras. |

---

## 4. Requisitos Não-Funcionais (RNF)

| ID | Categoria | Requisito |
|---|---|---|
| **RNF01** | **Confiabilidade da IA** | Toda resposta estruturada de plano deve ser validada com Pydantic antes de ser exibida ou salva, com mecanismo de nova tentativa (`MAX_TENTATIVAS = 2`) e fallback entre `json_schema` e `json_object`. |
| **RNF02** | **Segurança e Privacidade** | Segredos (`LLM_API_KEY`, chaves Langfuse) devem residir apenas em `.env`; senhas devem ser armazenadas como hash PBKDF2 com salt; páginas de dados exigem autenticação; consultas SQL devem ser parametrizadas e restringir dados ao usuário autenticado; texto em HTML customizado deve ser escapado. |
| **RNF03** | **Integridade Referencial** | O banco SQLite deve operar com `PRAGMA foreign_keys = ON` e exclusão em cascata (`ON DELETE CASCADE`) para planos (e futuramente mensagens de chat) ao remover uma atividade. |
| **RNF04** | **Observabilidade** | Quando as chaves Langfuse estiverem configuradas, a integração deve instrumentar chamadas ao LLM. Falhas ao enviar os eventos de finalização (`flush`) são ignoradas para preservar o fluxo principal; a tolerância a falhas ocorridas durante a própria chamada instrumentada deve ser verificada e aprimorada se necessário. |
| **RNF05** | **Usabilidade e Responsividade** | Interface limpa com paleta consistente independentemente do tema claro/escuro do navegador, feedback claro de erro/sucesso e adaptação para telas menores (`@media (max-width: 768px)`). |
| **RNF06** | **Desempenho** | Carregamento local das páginas em < 300 ms e timeout máximo configurado de 60s para chamadas à API de IA, com indicador visual (`st.spinner`). |
| **RNF07** | **Portabilidade** | Aplicação autocontida em Python + SQLite, executável via `streamlit run app.py` em Linux, Windows e macOS. |

---

## 5. Regras de Negócio (RN)

- **RN01 — Validação de Cadastro:** Nome entre 3 e 80 caracteres; descrição entre 10 e 1000 caracteres; prazo não pode ser anterior à data corrente no momento da criação; dificuldade restrita a `Fácil`, `Média` ou `Difícil`.
- **RN02 — Cálculo Determinístico de Tempo:** O tempo total do plano (`tempo_total_min`) deve ser calculado pela soma exata de `tempo_estimado_min` das etapas no código da aplicação, nunca confiado diretamente ao texto livre do modelo.
- **RN03 — Coerência Temporal:** Cada etapa deve possuir duração mínima de 5 minutos (`ge=5`), e o plano deve conter entre 3 e 8 etapas e 2 a 4 recomendações.
- **RN04 — Bloqueio de Duplicidade (v1.0) e Versionamento (v2.0):** Na v1.0, atividades concluídas ou que já possuem plano têm o botão de geração desabilitado. Na v2.0, novas gerações serão permitidas apenas via fluxo explícito de *Replanejamento*, mantendo rastreabilidade de versão.
- **RN05 — Exclusão em Cascata com Confirmação:** Excluir uma atividade exige confirmação explícita em dois cliques e remove permanentemente seus planos e interações associadas.
- **RN06 — Isolamento de Concluídas no Painel:** Atividades concluídas não aparecem nos cards de urgência nem na agenda de próximos prazos, mas permanecem contabilizadas nos indicadores totais e no histórico.

---

## 6. Histórias de Usuário Principais

1. **Como estudante**, quero cadastrar uma atividade com prazo e dificuldade para centralizar minhas entregas em um só lugar (`RF01`).
2. **Como estudante**, quero gerar automaticamente um plano de estudo dividido em etapas com tempo estimado para saber exatamente por onde começar (`RF04`).
3. **Como estudante (Etapa 2)**, quero ver subtarefas claras, técnica recomendada e critério de conclusão em cada etapa, além de marcar o que já finalizei (`RF07`, `RF08`).
4. **Como estudante (Etapa 3)**, quero conversar com a IA sobre meu plano para tirar dúvidas, pedir exemplos ou adaptar o cronograma quando meu tempo disponível mudar (`RF11`, `RF12`).
5. **Como estudante**, quero visualizar um painel com meus prazos mais urgentes e cobertura de planejamento para evitar atrasos (`RF03`).
