# Wireframes Simulados — StudyFlow

**Versão do Documento:** 1.0  
**Data:** 01/12/2026  
**Simulação Interativa:** Abra [`wireframe-simulado.html`](./wireframe-simulado.html) no navegador para navegar de forma interativa pelas telas simuladas (`v1.0 Atual` e `v2.0 Proposta`).

---

## 1. Mapa de Navegação

Antes da autenticação, as páginas de Painel, Atividades e Histórico ficam ocultas. O botão **Fazer login** no rodapé da sidebar abre um modal com login e criação de conta. Após autenticar, o rodapé exibe o nome do usuário e a ação **Sair**.

```mermaid
flowchart LR
    SB["Barra Lateral Fixa<br/>StudyFlow"] --> P1["1. Painel (Dashboard)"]
    SB --> P2["2. Atividades"]
    SB --> P3["3. Histórico"]
    P1 -->|"Botão: Nova atividade"| P2
    P2 -->|"Cadastro"| PREF["Coleta opcional de preferências"]
    PREF -->|"Responder ou pular"| R1["Geração e Card do Plano (Topo)"]
    P2 -->|"v2.0: Abrir Assistente"| IA["Drawer / Aba: Chat com IA"]
    P3 -->|"Expander do plano"| R2["Visualização do Plano Salvo"]
    P3 -->|"v2.0: Retomar conversa"| IA
```

---

## 2. Wireframes da Versão Atual (`v1.0` — Reconstrução Fiel)

### 2.1 Tela 1 — Painel (`pagina_painel`)

```text
+-------------------+-----------------------------------------------------------------------+
|  [Logo] StudyFlow |  Painel                                          [ + Nova atividade ] |
|  Planejador IA    |  Hoje, 1 de dezembro — veja o que precisa de atenção primeiro.        |
|-------------------|-----------------------------------------------------------------------|
| (o) Painel        |  [✓ 2/5 Concluídas]  [✦ 3 Planos]  [📅 2 Prazos 7d]  [🕒 4h30 Planej.]|
| ( ) Atividades    |                                                                       |
| ( ) Histórico     |  Prazos mais próximos                          +--------------------+ |
|                   |  As atividades que vencem primeiro.            | Agenda             | |
|                   |  +-------------+ +-------------+ +-----------+ | Próximos prazos.   | |
|                   |  | [Média][✓]  | | [Difícil][] | | [Fácil][] | |                    | |
|                   |  | POO em Java | | Calc. II    | | Resumo SO | | [03/dez] POO Java  | |
|                   |  | Estudar...  | | Lista 3...  | | Cap. 4... | |          Média     | |
|                   |  | 📅 Vence am.| | 📅 Em 3 d   | | 📅 Em 6 d | | [05/dez] Calc. II  | |
|                   |  +-------------+ +-------------+ +-----------+ |          Difícil   | |
|                   |                                                | [08/dez] Resumo SO | |
|                   |  +---------------------+ +-------------------+ |          Fácil     | |
|                   |  | Cobertura           | | Planos últimos 7d | +--------------------+ |
|                   |  |   ( 60% planejado ) | |   2   1   0   1   |                      |
|                   |  |  ● Com plano: 3     | |  [█] [▄] [ ] [▄]  |                      |
|                   |  |  ○ Sem plano: 2     | |  seg ter qua qui  |                      |
|                   |  +---------------------+ +-------------------+                      |
+-------------------+-----------------------------------------------------------------------+
```

### 2.2 Tela 2 — Atividades e Resultado do Plano (`pagina_atividades`)

```text
+-------------------+-----------------------------------------------------------------------+
|  StudyFlow        |  Atividades                                                           |
|  ( ) Painel       |  Cadastre suas atividades e gere um plano de execução para cada uma.  |
|  (o) Atividades   |-----------------------------------------------------------------------|
|  ( ) Histórico    |  +------------------------------------------------------------------+ |
|                   |  | [AREA RESULTADO] Plano gerado: POO em Java        [Modelo: ...]  | |
|                   |  | [Prioridade: Alta]              [Tempo estimado: 2h15]           | |
|                   |  | Análise da atividade: Exige domínio de herança e polimorfismo...  | |
|                   |  | Etapas de execução:                                              | |
|                   |  |  (1) Revisar conceitos base                         [45 min]    | |
|                   |  |  (2) Implementar exercícios de herança              [50 min]    | |
|                   |  |  (3) Simular prova prática                          [40 min]    | |
|                   |  | Recomendações: ✓ Pratique código... ✓ Faça pausas...            | |
|                   |  +------------------------------------------------------------------+ |
|                   |                                                                       |
|                   |  +------------------------------------------------------------------+ |
|                   |  | Nova atividade                                                   | |
|                   |  | Nome da atividade: [ Ex.: Estudar POO                           ] | |
|                   |  | Descrição:         [ Descreva o que precisa aprender...         ] | |
|                   |  | Prazo: [ DD/MM/AAAA ]      Dificuldade: [ Média           v ]    | |
|                   |  | [ + Cadastrar atividade ]                                        | |
|                   |  +------------------------------------------------------------------+ |
|                   |                                                                       |
|                   |  Minhas atividades (2 cadastradas)                                    |
|                   |  +------------------------------------------------------------------+ |
|                   |  | [Média] [Sem plano]                      📅 03/12/2026 · Em 2 d  | |
|                   |  | Lista de Cálculo II                                              | |
|                   |  | Resolver exercícios de integrais definidas e substituição.       | |
|                   |  | [ ✦ Gerar plano com IA ]  [ ✓ Concluir ]  [ 🗑 Excluir ]        | |
|                   |  +------------------------------------------------------------------+ |
+-------------------+-----------------------------------------------------------------------+
```

Após o cadastro, a versão atual abre um cartão de personalização antes da geração:

```text
+-----------------------------------------------------------------------+
| Vamos montar seu plano                                                |
| Para: Preparar apresentação sobre energia solar                       |
| [IA] Como prefere estudar? Quanto tempo tem por dia? Quais materiais  |
|      costuma usar e quais pontos quer que eu explique melhor?          |
| [Conte suas preferências (ou deixe em branco)_______________________]  |
| [Gerar plano personalizado]                 [Pular e gerar plano]      |
+-----------------------------------------------------------------------+
```

Essa é uma coleta inicial de uma resposta, não um chat contínuo. A resposta é usada na geração atual e não é persistida como histórico conversacional.

### 2.3 Tela 3 — Histórico (`pagina_historico`)

```text
+-------------------+-----------------------------------------------------------------------+
|  StudyFlow        |  Histórico de planos                                                  |
|  ( ) Painel       |  Consulte os planos de estudo que você já gerou.                      |
|  ( ) Atividades   |-----------------------------------------------------------------------|
|  (o) Histórico    |  [ 🔍 Digite parte do nome da atividade...                          ] |
|                   |  3 de 3 planejamento(s) exibido(s).                                   |
|                   |                                                                       |
|                   |  v POO em Java — 01/12/2026 14:20                                     |
|                   |    [Modelo: openai/gpt-oss-20b]                                       |
|                   |    (Renderização de exibir_plano: Prioridade, Tempo, Etapas, Recom.)  |
|                   |  > Redes de Computadores — 30/11/2026 19:05                           |
|                   |  > Banco de Dados SQL — 28/11/2026 10:15                              |
+-------------------+-----------------------------------------------------------------------+
```

---

## 3. Wireframes da Visão Evolutiva (`v2.0` — Etapas 2 e 3)

### 3.1 Etapa 2 — Plano de Estudo Detalhado e Acompanhável

Principais melhorias visuais e funcionais propostas sobre `exibir_plano`:
- **Barra de Progresso do Plano:** mostra quantas etapas/subtarefas já foram concluídas.
- **Resumo Executivo:** além de `Prioridade` e `Tempo estimado`, exibe **justificativa da prioridade** e **carga diária sugerida**.
- **Cartões de Etapa Ricos:** cada etapa passa a exibir:
  - Objetivo da etapa;
  - Técnica/método sugerido (badge);
  - Checklist interativo de subtarefas (`[x]`, `[ ]`);
  - Critério de conclusão (*"Como saber que terminei"*);
  - Recursos/tópicos sugeridos;
  - Botão para concluir a etapa ou pedir ajuda da IA naquela etapa.

```text
+-----------------------------------------------------------------------------+
| Plano de Estudo: POO em Java          Progresso: [██████░░░░] 1/3 etapas    |
| [Prioridade: Alta] [Tempo: 2h15] [Ritmo: 45 min/dia por 3 dias]             |
| Por que Alta? Prazo em 2 dias com dificuldade Média exige foco imediato.    |
+-----------------------------------------------------------------------------+
| Etapas de Execução                                                          |
|                                                                             |
| +-------------------------------------------------------------------------+ |
| | [✓] Etapa 1: Fundamentos de Classes e Encapsulamento          [45 min]  | |
| | Objetivo: Diferenciar atributos privados, getters/setters e construtores.| |
| | Técnica: Leitura ativa + mapa mental                                    | |
| | Subtarefas:                                                             | |
| |   [x] Ler resumo dos slides de encapsulamento (15 min)                  | |
| |   [x] Escrever 1 classe ContaBancaria do zero (20 min)                  | |
| |   [ ] Revisar erros comuns de visibilidade (10 min)                     | |
| | Critério de conclusão: Código compila sem expor atributos públicos.     | |
| | Recursos: Documentação oficial Java / Exercícios cap. 3                 | |
| | [ 💬 Explicar esta etapa ]  [ ? Gerar 3 questões ]                      | |
| +-------------------------------------------------------------------------+ |
```

### 3.2 Etapa 3 — Interação Contínua Usuário–IA (Tutor e Replanejamento)

Ao lado ou abaixo do plano selecionado, o estudante conta com um **Assistente IA Contextualizado**:

```text
+--------------------------------------+--------------------------------------+
|  Plano Vigente (v2)                  |  Assistente StudyFlow (IA)           |
|  [Ativo]  [Ver versão anterior]      |  Contexto: POO em Java (Etapa 2/3)   |
|--------------------------------------|--------------------------------------|
|  1. [✓] Fundamentos        45 min    |  Ações rápidas:                      |
|  2. [ ] Herança e Polim.   50 min    |  [⏱ Só tenho 30 min hoje]            |
|  3. [ ] Simulado prático   40 min    |  [🔍 Detalhar Etapa 2]               |
|                                      |  [📝 Gerar mini-quiz]                |
|                                      |--------------------------------------|
|                                      |  [IA]: Você já concluiu a Etapa 1!   |
|                                      |  Quer revisar polimorfismo antes dos |
|                                      |  exercícios da Etapa 2?              |
|                                      |                                      |
|                                      |  [Você]: Só tenho 30 min hoje. Pode  |
|                                      |  reorganizar a Etapa 2?              |
|                                      |                                      |
|                                      |  [IA]: Dividi a Etapa 2 em 2 blocos  |
|                                      |  de 25 min. [ Aplicar novo plano ]   |
|                                      |--------------------------------------|
|                                      |  [ Pergunte ou peça ajuste... ][ -> ]|
+--------------------------------------+--------------------------------------+
```
