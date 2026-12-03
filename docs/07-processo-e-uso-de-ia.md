# Processo de Desenvolvimento e Uso de IA — StudyFlow

**Versão do Documento:** 1.0  
**Data:** 01/12/2026  
**Finalidade:** registrar o processo identificável no repositório e apoiar a discussão da equipe

## 1. Como interpretar este registro

Este documento separa fatos que podem ser verificados no código, na configuração e no histórico Git de informações que precisam ser confirmadas pela equipe. As mensagens de commit ajudam a reconstruir a evolução técnica, mas não registram necessariamente reuniões, decisões informais, prompts usados em ferramentas externas ou todas as tentativas de implementação.

## 2. Passo a passo reconstruído

O histórico Git registra uma sequência de trabalho entre 24/11/2026 e 01/12/2026. Em linhas gerais:

1. **Estrutura inicial:** criação dos arquivos da aplicação e organização da estrutura do projeto.
2. **Configuração da integração de IA:** inclusão de configuração da IA, variáveis de ambiente de exemplo e dependências necessárias.
3. **Fluxo de planejamento:** organização inicial da interface em abas e configuração dos dados/etapas usados no plano.
4. **Validação de atividades:** definição de limites e validação de nome, descrição, prazo e dificuldade, com mensagens de sucesso e erro.
5. **Persistência e ciclo de vida:** implementação de exclusão com confirmação, remoção dos planos relacionados, bloqueio de plano duplicado e conclusão/reabertura de atividades.
6. **Interface:** atualização da estilização e configuração visual do Streamlit.
7. **Documentação e evolução:** criação do modelo de negócio, PRD, SDD, arquitetura, wireframes e simulação HTML; depois, detalhamento da abordagem GenAI, Langfuse e organização interna do software.

Essa sequência é um resumo do histórico versionado, não uma descrição completa de todas as decisões ou do trabalho feito fora do Git.

## 3. Tecnologias e frameworks identificados

| Tecnologia | Uso identificado |
|---|---|
| Python | Linguagem principal e lógica da aplicação. |
| Streamlit | Interface web, navegação, formulários e estado da sessão. |
| SQLite (`sqlite3`) | Persistência local de atividades e planos. |
| PBKDF2-SHA256 (`hashlib`) | Derivação segura de hashes de senha com salt aleatório para contas. |
| SDK `openai` | Cliente para chamadas a endpoints compatíveis com a API OpenAI. |
| Groq | Provedor padrão configurado pela URL `https://api.groq.com/openai/v1`; o modelo padrão configurado é `openai/gpt-oss-20b`. |
| Pydantic | Validação dos dados estruturados retornados pelo modelo. |
| Langfuse | Instrumentação opcional das chamadas ao LLM, se as chaves estiverem configuradas. |
| `python-dotenv` | Leitura de configurações a partir de `.env`. |
| HTML, CSS e SVG inline | Personalização visual da interface. |
| Git | Histórico de alterações e documentação das etapas versionadas. |

O fluxo de contas inclui cadastro, login/logout, bloqueio de tentativas inválidas e isolamento de atividades/planos por usuário. A recuperação de senha foi retirada do escopo desta versão.

### Ferramentas de IA utilizadas pela equipe

O responsável informou que foram utilizadas **Claude**, **Antigravity** e **Codex** com os seguintes papéis:

- **Claude:** montagem do projeto, desde o planejamento até a primeira versão utilizada.
- **Antigravity:** análise e documentação.
- **Codex:** ajustes gerais.

As dependências Python constam em `requirements.txt`; os valores padrão e nomes de configuração podem ser consultados em `.env.example`. O arquivo de exemplo não contém as credenciais privadas da equipe.

## 4. Estratégia GenAI e prompt atual

O projeto usa **IA generativa**, e não um modelo de classificação, para criar o plano de estudo. Após o cadastro, a interface faz uma pergunta inicial opcional sobre rotina, materiais e preferências; o usuário responde ou pula. O modelo recebe essa resposta junto com nome, descrição, prazo e dificuldade; o prazo é convertido em uma situação textual (vencido, vence hoje ou dias restantes). A resposta deve ser JSON e é validada com os modelos `Plano` e `Etapa` do Pydantic. Essa resposta não é persistida como histórico conversacional.

O prompt de sistema atual está definido como `SYSTEM_PROMPT` em `ai.py`. Em resumo, ele orienta o modelo a:

- atuar como assistente de planejamento acadêmico;
- responder somente com JSON válido, sem texto externo;
- escrever em português do Brasil;
- combinar dificuldade e prazo para sugerir prioridade;
- gerar justificativa da prioridade e ritmo diário sugerido;
- criar de 3 a 8 etapas sequenciais, cada uma realizável em uma sessão, com objetivo, passo a passo, subtarefas, método, critério de conclusão e recursos/termos de busca;
- manter tempos coerentes e reduzir o escopo quando o prazo for curto;
- fornecer de 2 a 4 recomendações objetivas.

O código usa `temperature=0.3`, solicita primeiro `json_schema` e recorre a `json_object` se o provedor/modelo rejeitar esse formato. Se o JSON for inválido ou não passar pela validação Pydantic, tenta novamente com uma instrução corretiva, até o limite configurado.

O texto acima resume o prompt que está no código; não é um registro de todos os prompts usados durante a concepção ou em ferramentas de IA externas.

## 5. Revisão humana e controles

- A resposta do LLM não é persistida como plano válido até passar pela validação estrutural.
- O tempo total é calculado no código pela soma das etapas.
- A aplicação apresenta o plano ao estudante, que decide como utilizá-lo.
- Chaves de API devem ficar em `.env`, nunca em commits ou neste documento.
- Langfuse é opcional. Não incluir neste documento chaves, conteúdo de atividades reais ou dados pessoais.

### 6. Temas das conversas com a IA

1. Planejamento do projeto.
2. Definição do problema que o StudyFlow busca resolver.
3. Desenho da ideia e definição do escopo inicial.
4. Início do desenvolvimento.
5. Ajustes na aplicação e implementação da documentação.
