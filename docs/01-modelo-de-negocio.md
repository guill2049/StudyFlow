# Modelo de Negócio e Ideação — StudyFlow

**Versão do Documento:** 1.0  
**Data:** 01/12/2026  
**Produto:** StudyFlow — Organização acadêmica inteligente com IA  

---

## 1. Ideação e Contextualização do Problema

### 1.1 O Problema
Estudantes universitários, vestibulandos e autodidatas frequentemente enfrentam três gargalos centrais na gestão de suas rotinas acadêmicas:

1. **Paralisia diante da complexidade:** Ao receber um trabalho extenso, prova ou tema denso (ex.: *"Estudar Programação Orientada a Objetos"*), o estudante tem dificuldade em quebrar o objetivo em sessões acionáveis.
2. **Subestimação de tempo e esforço:** Sem estimativa realista por etapa, prazos acumulam e geram estudo de última hora, queda de desempenho e estresse.
3. **Ferramentas genéricas desconectadas da execução:** Listas de tarefas tradicionais (To-Do lists) armazenam *o que* fazer, mas não orientam *como* estudar, *por onde começar* nem *como adaptar o plano* quando o prazo aperta.

### 1.2 A Solução (StudyFlow)
O **StudyFlow** transforma atividades acadêmicas brutas (nome, descrição, prazo e dificuldade) em **planos de execução estruturados, realistas e priorizados por inteligência artificial**, integrando cadastro de tarefas, dashboard de prazos, geração validada de roteiros de estudo e histórico consultável em uma única interface simples.

---

## 2. Proposta de Valor

| Dimensão | Valor Entregue ao Usuário |
|---|---|
| **Clareza imediata** | Converte uma descrição vaga de atividade em 3 a 8 etapas sequenciais concluíveis em sessões focadas. |
| **Gestão realista de tempo** | Calcula automaticamente o tempo total estimado e ajusta o escopo das etapas conforme a proximidade do prazo. |
| **Priorização objetiva** | Cruza dificuldade percebida (`Fácil`, `Média`, `Difícil`) com dias restantes para definir prioridade (`Baixa`, `Média`, `Alta`). |
| **Visão consolidada** | Dashboard com indicadores de conclusão, prazos críticos em 7 dias, cobertura de planejamento e agenda visual. |
| **Confiabilidade técnica** | Saídas da IA validadas por contrato estrito (`Pydantic`), evitando respostas soltas ou inconsistentes. |

---

## 3. Público-Alvo e Personas

### 3.1 Segmentação de Mercado
- **Segmento Primário (B2C):** Estudantes de graduação e pós-graduação (especialmente cursos de tecnologia, exatas e saúde) com múltiplas entregas simultâneas.
- **Segmento Secundário (B2C):** Vestibulandos, concurseiros e estudantes autodidatas.
- **Segmento Institucional (B2B2C - Visão Futura):** Instituições de ensino superior, cursinhos e programas de tutoria acadêmica que desejam oferecer planejamento assistido por IA aos alunos.

### 3.2 Personas

#### Persona 1 — Lucas, 21 anos (Estudante de Ciência da Computação)
- **Contexto:** Cursa 6 disciplinas, faz estágio de meio período e acumula listas de exercícios e projetos práticos.
- **Dor:** Sabe *o que* precisa entregar, mas trava na hora de dividir projetos grandes em blocos de 45–60 minutos entre o estágio e as aulas.
- **Objetivo com o StudyFlow:** Cadastrar a entrega da semana, gerar um passo a passo realista para os dias livres e acompanhar o que já concluiu.

#### Persona 2 — Mariana, 24 anos (Concurseira / Pós-graduanda)
- **Contexto:** Precisa revisar vários tópicos teóricos com diferentes níveis de dificuldade até a data da prova.
- **Dor:** Perde tempo montando cronogramas manuais que ficam obsoletos assim que atrasa um dia.
- **Objetivo com o StudyFlow:** Ter planos com metas claras, recomendações práticas de estudo e capacidade de ajustar/conversar com a IA quando a rotina muda.

---

## 4. Business Model Canvas (BMC)

```mermaid
flowchart TB
    subgraph BMC["Business Model Canvas — StudyFlow"]
        direction TB
        KP["<b>Parcerias-Chave</b><br/>• Provedores de LLM (Groq / OpenAI)<br/>• Plataformas de observabilidade (Langfuse)<br/>• Instituições de ensino e centros acadêmicos<br/>• Comunidades estudantis"]
        KA["<b>Atividades-Chave</b><br/>• Engenharia de prompts pedagógicos<br/>• Evolução da UX e clareza dos planos<br/>• Monitoramento de custo/latência de IA<br/>• Manutenção da camada de dados"]
        VP["<b>Proposta de Valor</b><br/>• Transformar tarefas acadêmicas em planos acionáveis com IA<br/>• Priorização por prazo e dificuldade<br/>• Clareza de etapas, metas e recursos<br/>• Interação contínua para adaptar o estudo"]
        CR["<b>Relacionamento</b><br/>• Autoatendimento intuitivo<br/>• Coleta inicial de preferências antes da geração<br/>• Assistente IA contínuo como evolução futura"]
        CS["<b>Segmentos de Clientes</b><br/>• Universitários e pós-graduandos<br/>• Vestibulandos e concurseiros<br/>• Instituições de ensino (B2B)"]
        KR["<b>Recursos-Chave</b><br/>• Motor de geração estruturada (ai.py + Pydantic)<br/>• Contas e dados isolados por usuário<br/>• Banco de histórico e atividades<br/>• Telemetria Langfuse para qualidade"]
        CH["<b>Canais</b><br/>• Aplicação Web (Streamlit / Cloud)<br/>• Repositório GitHub & Comunidades<br/>• Parcerias universitárias"]
        C["<b>Estrutura de Custos</b><br/>• Consumo de tokens de API LLM<br/>• Hospedagem Web + Banco em nuvem<br/>• Observabilidade e monitoramento"]
        R["<b>Fontes de Receita</b><br/>• Freemium (limite de planos/mês)<br/>• Assinatura Pro (IA interativa + replanejamento)<br/>• Licenciamento Institucional (B2B)"]
    end
```

---

## 5. Estratégia de Monetização (Modelo Futuro)

Embora a versão atual seja um projeto acadêmico gratuito publicado no Streamlit Community Cloud, o modelo de negócio comporta evolução direta para SaaS educacional. Localmente usa `.env`; na implantação, as credenciais devem ser mantidas nos Secrets do provedor:

| Plano | Público | Recursos Incluídos | Modelo de Cobrança |
|---|---|---|---|
| **Gratuito (Starter)** | Estudantes iniciantes | Cadastro ilimitado de atividades, dashboard de prazos, até 10 gerações de plano/mês com modelo padrão. | R$ 0 / mês |
| **Estudante Pro** | Uso intenso e personalizado | Planos detalhados ilimitados, subtarefas/checklists, chat interativo com a IA para tirar dúvidas e replanejar etapas, exportação (PDF/Markdown) e sincronização em nuvem. | Assinatura mensal acessível (ex.: R$ 19,90/mês) |
| **Campus / Institucional** | Faculdades e cursinhos | Painel administrativo agregado, SSO institucional, limites customizados de IA e trilha pedagógica alinhada à ementa. | Licença anual por aluno ativo |

---

## 6. Análise Competitiva e Diferenciais

| Solução / Categoria | Pontos Fortes | Limitações frente ao StudyFlow |
|---|---|---|
| **Apps de Tarefas (Todoist, TickTick)** | Ótimos para checklists e lembretes rápidos. | Não analisam a complexidade acadêmica nem geram roteiro pedagógico de execução. |
| **Notion / Planilhas Manuais** | Alta flexibilidade de organização. | Exigem tempo elevado de configuração manual; zero automação nativa de estudo sem prompts manuais. |
| **Chats Genéricos de IA (ChatGPT, Claude)** | Geram planos detalhados sob demanda. | Perdem o contexto de prazos/conclusões das demais matérias, não mantêm dashboard de cobertura nem validação estruturada persistente. |
| **StudyFlow (Diferencial)** | Une **gestão de prazos + geração estruturada e detalhada com IA + coleta de preferências + dashboard e histórico vinculados**. | A coleta atual é inicial e pontual; conversa contínua, progresso por etapa e replanejamento permanecem como evoluções futuras. |

---

## 7. Métricas-Chave de Sucesso (KPIs)

- **Taxa de Cobertura de Planejamento:** Percentual de atividades cadastradas que possuem plano gerado (já medida no Painel atual).
- **Taxa de Conclusão no Prazo:** Percentual de atividades concluídas antes ou na data do prazo (`concluida_em <= prazo`).
- **Aderência ao Plano (v2.0):** Percentual de etapas concluídas pelo usuário dentro de cada plano gerado.
- **Engajamento com a IA (v2.0):** Média de interações/refinamentos realizados por plano e taxa de replanejamento bem-sucedido.
- **Qualidade Técnica de IA (Langfuse):** Taxa de sucesso na validação Pydantic de primeira tentativa, latência média de geração e custo por plano.
