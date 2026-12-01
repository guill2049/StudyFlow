# Plano de Desenvolvimento — StudyFlow

**Versão do Documento:** 1.0  
**Data:** 01/12/2026  
**Status:** Proposta de sequência para discussão  
**Base:** PRD, SDD, arquitetura, wireframes e implementação atual (`v1.0`)

Este plano organiza a evolução do StudyFlow em entregas revisáveis. As fases não têm datas nem responsáveis atribuídos: o grupo deve defini-los conforme disponibilidade e prioridades.

## 1. Objetivo e premissas

Consolidar a versão local atual e evoluir primeiro a clareza e o acompanhamento dos planos; depois, adicionar interação conversacional. A implementação atual já cobre cadastro e gestão de atividades, geração única de planos com GenAI, dashboard, histórico e persistência SQLite.

Premissas para discussão:

- Manter Python, Streamlit e SQLite enquanto o projeto for usado localmente ou em demonstração acadêmica.
- Manter GenAI via API compatível com OpenAI, com validação Pydantic.
- Tratar o uso de Langfuse como opcional por configuração, sem colocar credenciais no repositório.
- Usar os requisitos RF07–RF14 do PRD e os wireframes v2.0 como base das próximas funcionalidades.
- Rever este plano após estimar esforço, dependências e disponibilidade da equipe.

## 2. Fases propostas

### Fase 0 — Alinhamento e preparação

**Objetivo:** fechar o escopo da próxima entrega e estabelecer uma referência funcional da versão atual.

**Atividades:**

1. Revisar RF07–RF14 e os wireframes da Etapa 2 e da Etapa 3.
2. Escolher quais itens entram na primeira entrega e registrar critérios de aceite.
3. Atribuir responsáveis, estimativas e datas no planejamento da equipe.
4. Confirmar o comportamento esperado quando Langfuse estiver ausente ou indisponível.

**Critério de conclusão:** escopo priorizado, critérios de aceite definidos e tarefas atribuídas.

### Fase 1 — Confiabilidade e rastreabilidade da geração

**Objetivo:** tornar a geração estruturada previsível e observável antes de ampliar a experiência com IA.

**Atividades:**

1. Revisar validações do schema, tentativas, fallback de formato JSON e mensagens de erro.
2. Verificar o comportamento da integração Langfuse com e sem credenciais e documentar o resultado.
3. Confirmar quais metadados podem ser enviados à telemetria, evitando incluir conteúdo pessoal desnecessário.
4. Registrar modelo, provedor e versão do prompt nos planos ou na telemetria, conforme decisão do grupo.

**Critério de conclusão:** fluxo de geração e modo degradado documentados, com erros e validação observáveis sem exposição indevida de dados.

### Fase 2 — Planos detalhados e progresso (PRD Etapa 2)

**Objetivo:** tornar cada plano mais acionável e permitir acompanhar sua execução.

**Atividades:**

1. Evoluir os modelos Pydantic para incluir objetivo, subtarefas, método, critério de conclusão, recursos e justificativa de prioridade (RF07).
2. Definir migração e persistência retrocompatível para planos existentes e progresso (RF08).
3. Implementar marcação de etapas/subtarefas e cálculo de progresso.
4. Atualizar a apresentação do plano com resumo executivo e hierarquia visual (RF09), seguindo os wireframes.
5. Implementar edição de atividade, incluindo regras para atividades com plano existente (RF10).

**Critérios de conclusão:** planos antigos continuam consultáveis; planos novos atendem ao schema; progresso persiste após reiniciar a aplicação; alterações de atividade respeitam as regras de negócio.

### Fase 3 — Tutor e replanejamento (PRD Etapa 3)

**Objetivo:** oferecer interação contextualizada sem perder o histórico nem substituir planos sem confirmação.

**Atividades:**

1. Definir limites e contexto enviado ao LLM: atividade, plano vigente, progresso e histórico recente.
2. Implementar chat por atividade e persistência das mensagens (RF11 e RF14).
3. Implementar ações rápidas de apoio ao estudo por etapa (RF13).
4. Implementar replanejamento com prévia, confirmação e versionamento do plano (RF12).
5. Instrumentar chat e replanejamento no Langfuse, com tratamento de dados e custo.

**Critérios de conclusão:** conversas podem ser retomadas; a IA recebe contexto correto; o usuário confirma antes de ativar uma nova versão; versões anteriores permanecem consultáveis.

### Fase 4 — Preparação para uso compartilhado (opcional)

**Objetivo:** avaliar a passagem de aplicação local para serviço compartilhado, somente se fizer parte do escopo do grupo.

**Atividades para decisão:** autenticação e isolamento por usuário, banco de dados de servidor, estratégia de deploy, limites de uso da API, backup e política de privacidade.

**Critério de entrada:** decisão explícita do grupo sobre público, hospedagem e responsabilidades operacionais. Esta fase não é pré-requisito para concluir a versão acadêmica local.

## 3. Prioridade sugerida

| Prioridade | Entrega | Motivo |
|---|---|---|
| P0 | Fase 0 — alinhamento | Evita iniciar trabalho com escopo ou critérios ambíguos. |
| P1 | Fase 1 — confiabilidade e observabilidade | Reduz risco antes de ampliar a geração e adicionar novas chamadas de IA. |
| P1 | Fase 2 — detalhamento e progresso | Entrega valor direto à rotina de estudo e já está descrita no PRD e wireframes. |
| P2 | Fase 3 — chat e replanejamento | Depende de contexto, persistência e decisões de versionamento. |
| P3 | Fase 4 — uso compartilhado | Aumenta escopo operacional e só deve avançar se houver necessidade. |

## 4. Dependências e decisões em aberto

- O schema detalhado precisa ser definido antes de persistir progresso granular.
- A estratégia de versionamento de planos precisa ser definida antes do replanejamento.
- O escopo e a retenção do histórico de chat precisam ser acordados antes de habilitar conversas persistentes.
- A política de envio de conteúdo à API do LLM e à telemetria precisa ser clara para os usuários.
- O grupo precisa decidir se edição de atividade invalida, preserva ou exige replanejar um plano existente.
- Responsáveis, estimativas, datas, processo de revisão e forma de validação ainda devem ser preenchidos pela equipe.

## 5. Acompanhamento

Para cada tarefa acordada, registrar: responsável, prioridade, dependências, critério de aceite, status e evidência de conclusão. Revisar o plano ao final de cada fase e atualizar este documento quando decisões mudarem.
