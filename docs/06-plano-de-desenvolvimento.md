# Plano de Desenvolvimento — StudyFlow

**Versão do Documento:** 1.0  
**Data:** 01/12/2026  
**Status:** Histórico realizado e próximos passos
**Base:** PRD, SDD, arquitetura, wireframes e implementação atual (`v1.0`)

Este documento registra as etapas já realizadas e organiza as próximas evoluções. **Guilherme Andrade Gomes de Holanda é o único responsável pelo projeto.** As datas das etapas iniciais não foram registradas. Documentação e ajustes foram concluídos em **01/12/2026**.

## 1. Objetivo e premissas

Consolidar a versão local atual e evoluir o acompanhamento dos planos e a interação conversacional. A implementação atual cobre cadastro e gestão de atividades, geração detalhada de planos com GenAI, coleta opcional de preferências antes da geração, dashboard, histórico e persistência SQLite.

Premissas para discussão:

- Manter Python, Streamlit e SQLite enquanto o projeto for usado localmente ou em demonstração acadêmica.
- Manter GenAI via API compatível com OpenAI, com validação Pydantic.
- Tratar o uso de Langfuse como opcional por configuração, sem colocar credenciais no repositório.
- Usar os requisitos RF07–RF14 do PRD e os wireframes v2.0 como base das próximas funcionalidades.
- Rever este plano após estimar esforço, dependências e disponibilidade da equipe.

## 2. Etapas realizadas

As datas de planejamento, organização e desenvolvimento não foram lembradas/registradas. As etapas abaixo resumem o processo realizado, sem inventar datas ou durações.

| Etapa | Atividades realizadas | Período | Responsável | Situação |
|---|---|---|---|---|
| Planejamento | Definição do problema, proposta de valor, público, escopo e requisitos do StudyFlow. | Data não registrada | Guilherme Andrade Gomes de Holanda | Concluída |
| Organização | Estruturação dos módulos, dados, tecnologias e fluxo de trabalho do projeto. | Data não registrada | Guilherme Andrade Gomes de Holanda | Concluída |
| Desenvolvimento | Implementação da aplicação, gestão de atividades, persistência, geração de planos com GenAI, interface, contas, autenticação, rate limiting e isolamento de dados. | Datas não registradas | Guilherme Andrade Gomes de Holanda | Concluída para a versão atual |
| Documentação | Elaboração e atualização do modelo de negócio, PRD, SDD, arquitetura, wireframes, processo de IA e plano de desenvolvimento. | 01/12/2026 | Guilherme Andrade Gomes de Holanda | Concluída |
| Ajustes | Detalhamento dos planos, inclusão de orientação sobre recursos de estudo e fluxo de coleta de preferências antes da geração; validação manual pela interface. | 01/12/2026 | Guilherme Andrade Gomes de Holanda | Concluída |

## 3. Próximas fases propostas

### Fase 0 — Alinhamento e preparação

**Objetivo:** fechar o escopo da próxima entrega e estabelecer uma referência funcional da versão atual.

**Atividades:**

1. Revisar RF08, RF10–RF14 e os wireframes das evoluções pendentes (RF07 e RF09 já implementados).
2. Escolher quais itens entram na primeira entrega e registrar critérios de aceite.
3. Definir estimativas e datas para as próximas entregas.
4. Confirmar o comportamento esperado quando Langfuse estiver ausente ou indisponível.

**Critério de conclusão:** escopo priorizado, critérios de aceite e sequência de trabalho definidos.

### Fase 1 — Confiabilidade e rastreabilidade da geração (pendente)

**Objetivo:** tornar a geração estruturada previsível e observável antes de ampliar a experiência com IA.

**Atividades:**

1. Revisar validações do schema, tentativas, fallback de formato JSON e mensagens de erro.
2. Verificar o comportamento da integração Langfuse com e sem credenciais e documentar o resultado.
3. Confirmar quais metadados podem ser enviados à telemetria, evitando incluir conteúdo pessoal desnecessário.
4. Registrar modelo, provedor e versão do prompt nos planos ou na telemetria, conforme decisão do grupo.

**Critério de conclusão:** fluxo de geração e modo degradado documentados, com erros e validação observáveis sem exposição indevida de dados.

### Fase 2 — Progresso dos planos (pendente; detalhamento concluído)

**Objetivo:** permitir acompanhar a execução de cada etapa e subtarefa. O detalhamento e a visualização clara dos planos já foram implementados.

**Atividades:**

1. Definir e implementar persistência para progresso das etapas/subtarefas (RF08).
2. Implementar marcação de etapas/subtarefas e cálculo do progresso.
3. Avaliar edição de atividade e regras para atividades com plano existente (RF10).

**Critérios de conclusão:** planos antigos continuam consultáveis; planos novos atendem ao schema; progresso persiste após reiniciar a aplicação; alterações de atividade respeitam as regras de negócio.

### Fase 3 — Tutor e replanejamento (parcial; intake de preferências implementado)

**Objetivo:** oferecer interação contextualizada sem perder o histórico nem substituir planos sem confirmação.

**Atividades:**

1. Expandir a coleta atual de preferências para conversa contextual com perguntas de acompanhamento.
2. Definir limites e contexto enviado ao LLM: atividade, plano vigente, progresso e histórico recente.
3. Implementar chat por atividade e persistência das mensagens (RF11 e RF14).
4. Implementar ações rápidas de apoio ao estudo por etapa (RF13).
5. Implementar replanejamento com prévia, confirmação e versionamento do plano (RF12).
6. Instrumentar chat e replanejamento no Langfuse, com tratamento de dados e custo.

**Critérios de conclusão:** conversas podem ser retomadas; a IA recebe contexto correto; o usuário confirma antes de ativar uma nova versão; versões anteriores permanecem consultáveis.

### Fase 4 — Persistência e operação hospedada (pendente)

**Objetivo:** tornar confiável a retenção dos dados e a configuração operacional da versão já publicada no Streamlit Community Cloud.

**Atividades:** migrar `studyflow.db` para banco persistente externo; confirmar configuração de Secrets/variáveis do app; definir backup, limites de uso da API e política de privacidade. Autenticação e isolamento por usuário já estão implementados.

**Critério de conclusão:** dados persistem fora do filesystem efêmero do contêiner, credenciais ficam na configuração segura do provedor e há procedimento de backup.

## 4. Prioridade sugerida

| Prioridade | Entrega | Motivo |
|---|---|---|
| P0 | Fase 0 — alinhar próximos critérios | Confirma o escopo restante e evita retrabalho. |
| P1 | Fase 1 — confiabilidade e observabilidade | Reduz risco antes de ampliar as chamadas de IA. |
| P1 | Fase 2 — persistência do progresso | Completa o acompanhamento das etapas. |
| P2 | Fase 3 — chat e replanejamento | Amplia a interação além da coleta inicial de preferências. |
| P1 | Fase 4 — persistência hospedada | Evita perda de dados no ambiente Cloud e completa a operação da versão publicada. |

## 5. Dependências e decisões em aberto

- O schema detalhado precisa ser definido antes de persistir progresso granular.
- A estratégia de versionamento de planos precisa ser definida antes do replanejamento.
- O escopo e a retenção do histórico de chat precisam ser acordados antes de habilitar conversas persistentes.
- A política de envio de conteúdo à API do LLM e à telemetria precisa ser clara para os usuários.
- O grupo precisa decidir se edição de atividade invalida, preserva ou exige replanejar um plano existente.
- Definir datas e estimativas reais para as próximas fases.
- Definir processo de revisão e validação das entregas futuras.

## 6. Acompanhamento

Para cada tarefa acordada, registrar: responsável (Guilherme Andrade Gomes de Holanda), prioridade, dependências, critério de aceite, status e evidência de conclusão. Revisar o plano ao final de cada fase e atualizar este documento quando decisões mudarem.
