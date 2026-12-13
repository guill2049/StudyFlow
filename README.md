# StudyFlow

<p align="center">
  <strong>Organização acadêmica inteligente com inteligência artificial</strong>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python">
  <img src="https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite">
  <img src="https://img.shields.io/badge/Groq-F55036?style=for-the-badge&logo=groq&logoColor=white" alt="Groq">
  <img src="https://img.shields.io/badge/Pydantic-E92063?style=for-the-badge&logo=pydantic&logoColor=white" alt="Pydantic">
  <<img src="https://img.shields.io/badge/Langfuse-000000?style=for-the-badge&logo=langfuse&logoColor=white" alt="Langfuse">
</p>

---

## Sobre o projeto

O **StudyFlow** é uma aplicação desenvolvida para auxiliar estudantes na organização de suas atividades acadêmicas e no planejamento de suas rotinas de estudo.

A aplicação permite cadastrar atividades, definir prazos e níveis de dificuldade, acompanhar sua conclusão e utilizar inteligência artificial para gerar planos de execução personalizados.

O estudante pode informar suas preferências e seu contexto de estudo para orientar a geração do plano. A aplicação usa SQLite para os dados e um provedor compatível com a API da OpenAI — Groq por padrão — para gerar os planejamentos.

## Aplicação publicada

A versão atual está disponível no [Streamlit Community Cloud](https://studyflow-ai-app.streamlit.app/).

O app continua usando o arquivo local `studyflow.db`. O Community Cloud não garante que arquivos locais persistam entre reinicializações ou ciclos de vida do app; portanto, os dados podem ser perdidos. Para uso duradouro, migre para um banco externo persistente antes de tratar o ambiente hospedado como armazenamento confiável. [Documentação do Streamlit sobre conexão a dados](https://docs.streamlit.io/develop/concepts/connections/connecting-to-data).

As credenciais de produção devem ser configuradas nas definições/Secrets do app no Streamlit Community Cloud, nunca em commits ou no `.env.example`. A configuração local continua usando `.env`. Consulte [Secrets no Community Cloud](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management). O código atual lê as variáveis por `os.getenv`/`python-dotenv`; confirme que as chaves do provedor LLM estão disponíveis como variáveis de ambiente no ambiente hospedado.

O aplicativo oferece criação de conta, login, logout e exclusão de conta com confirmação por senha. As senhas são armazenadas como hashes PBKDF2, o acesso às páginas de dados exige autenticação e atividades/planos são filtrados pelo usuário. Tentativas inválidas de login e de confirmação de exclusão são limitadas a cinco por e-mail em uma janela de 15 minutos.

## Funcionalidades

### Gerenciamento de atividades

- Cadastro de atividades acadêmicas com nome, descrição, prazo e dificuldade.
- Validação dos dados antes do cadastro.
- Classificação da dificuldade em três níveis: Fácil, Média e Difícil.
- Separação entre cadastro e consulta: a página **Cadastro** contém o formulário e as preferências para a IA.
- Após gerar um plano, a página de cadastro apresenta **Acessar plano**, que abre o plano recém-gerado na página **Atividades**.
- Edição do nome, descrição, prazo e dificuldade da atividade.
- Alterações nos dados marcam os planos existentes como desatualizados e habilitam a geração de um plano atualizado.
- Conclusão e reabertura de atividades, com registro da data de conclusão.
- Exclusão de atividades com confirmação. Os planos associados também são excluídos.
- Atividades e planos são associados à conta autenticada e isolados por usuário.

### Contas e acesso
- Cadastro com nome, e-mail e senha (mínimo de 10 caracteres).
- Login e logout pela interface.
- Bloqueio temporário após cinco tentativas inválidas de login por e-mail em 15 minutos.
- Exclusão de conta pelo menu de configurações ao lado do nome do usuário, com confirmação explícita e validação da senha. Atividades e planos associados são removidos em cascata.
- As páginas Painel, Cadastro e Atividades ficam inacessíveis sem login.
- Recuperação de senha não está incluída nesta versão.

### Planejamento com inteligência artificial

- Geração de planos personalizados para atividades.
- Opção para informar preferências e contexto de estudo ou pular essa etapa.
- Planos estruturados e validados com Pydantic.
- Priorização baseada no prazo e na dificuldade.
- Etapas com objetivos, subtarefas, método sugerido, critério de conclusão, recursos e tempo estimado.
- Identificação de planos vigentes e desatualizados.
- Ao gerar um plano atualizado, a nova versão se torna vigente e as anteriores permanecem disponíveis.

### Listagem e acompanhamento

- Armazenamento dos planos gerados e do modelo utilizado.
- Lista de atividades com nome, descrição, prazo, dificuldade e status; os planos aparecem abaixo do card correspondente.
- Busca por nome ou descrição da atividade e pelo conteúdo dos planos.
- Filtros por situação, dificuldade e prazo.
- Numeração cronológica dos planos: a primeira versão é Plano 1 e cada atualização recebe o próximo número.
- Identificação visual do plano vigente e das versões anteriores.
- Exclusão automática dos planos relacionados quando uma atividade é removida.

### Dashboard

- Indicadores de atividades concluídas, planos gerados e tempo planejado.
- Visualização de prazos e atividades.
- Destaque para atividades vencidas ou próximas do prazo.
- Acompanhamento da cobertura de planejamento.
- Gráfico de planos gerados nos últimos sete dias.
- Ação para concluir atividades diretamente nos cards do painel.

### Interface

- Interface desenvolvida com Streamlit.
- Navegação entre Painel, Cadastro e Atividades.
- Componentes visuais personalizados com CSS.
- Cards informativos e indicadores.
- Alternância entre tema claro e escuro, incluindo campos, cartões, alertas e estados interativos.
- Layout voltado à simplicidade e facilidade de utilização.

## Tecnologias utilizadas

| Tecnologia | Finalidade |
|---|---|
| Python | Linguagem principal da aplicação. |
| Streamlit | Construção da interface e interação com o usuário. |
| SQLite | Armazenamento de atividades e planos no arquivo `studyflow.db` (localmente e no contêiner hospedado; o Cloud não garante persistência do arquivo). |
| Groq API | Provedor padrão para geração de planos com IA. |
| OpenAI SDK | Comunicação com provedores compatíveis com a API da OpenAI. |
| Pydantic | Validação e estruturação dos dados retornados pela IA. |
| Langfuse | Observabilidade das chamadas de IA quando configurado. |
| HTML e CSS | Personalização dos componentes visuais da interface. |

## Arquitetura do projeto

A aplicação é organizada em módulos para separar as responsabilidades principais do sistema.

```text
StudyFlow/
├── app.py              # Interface e fluxo principal da aplicação
├── db.py               # Operações e gerenciamento do banco de dados
├── ai.py               # Integração com o provedor de IA e geração de planos
├── requirements.txt    # Dependências do projeto
├── .env.example        # Modelo das variáveis de ambiente
├── .gitignore          # Arquivos e diretórios ignorados pelo Git
├── README.md           # Documentação do projeto
├── .streamlit/
│   └── config.toml     # Configuração visual do Streamlit
├── docs/               # Documentação de negócio, requisitos e arquitetura
└── studyflow.db        # Banco SQLite, criado localmente durante a execução
```

### Responsabilidades dos módulos

**`app.py`**

Responsável pela interface, navegação, temas, cadastro e edição das atividades, consulta e filtragem da página Atividades, conclusão de atividades, gerenciamento visual da conta e geração dos planos.

**`db.py`**

Responsável pela conexão com o SQLite e pelas operações de persistência de contas, atividades e planos, incluindo autenticação, edição, exclusão em cascata, conclusão e versionamento dos planos vigentes.

**`ai.py`**

Responsável pela comunicação com um provedor compatível com a API da OpenAI, pela geração de planos e pela validação das respostas com Pydantic. O provedor, a URL, o modelo e a chave são configurados por variáveis de ambiente.

## Banco de dados

O StudyFlow utiliza SQLite para armazenar os dados localmente. O arquivo `studyflow.db` é criado na pasta do projeto quando a aplicação é inicializada.

O banco possui três entidades principais:

### Usuários

Armazena nome, e-mail e hash de senha. Cada atividade pertence a uma conta.

### Atividades

Armazena as informações cadastradas pelo estudante:

- Identificador da atividade.
- Nome e descrição.
- Prazo.
- Nível de dificuldade.
- Data de criação.
- Data de conclusão, quando concluída.

### Planos

Armazena os planejamentos gerados pela inteligência artificial:

- Identificador do plano.
- Identificador da atividade relacionada.
- Conteúdo do plano.
- Modelo de IA utilizado.
- Data de criação.
- Indicação de vigência, que distingue o plano atual das versões anteriores.

### Relacionamento

Cada plano pertence a uma atividade. O relacionamento utiliza uma chave estrangeira com `ON DELETE CASCADE`, para que os planos relacionados sejam removidos quando a atividade for excluída.

A interface permite gerar um plano quando a atividade ainda não tem um ou quando seus dados foram alterados. As versões antigas são preservadas; ao salvar uma nova, ela passa a ser a vigente.

## Inteligência artificial

A geração dos planejamentos usa um provedor compatível com a API da OpenAI. A configuração padrão aponta para a API da Groq; os valores podem ser alterados pelas variáveis de ambiente.

O fluxo funciona assim:

1. O estudante cadastra uma atividade.
2. A aplicação oferece a opção de informar preferências e contexto de estudo.
3. O estudante pode preencher essas informações ou pular essa etapa.
4. O módulo `ai.py` envia os dados ao provedor configurado.
5. A resposta é estruturada e validada com Pydantic.
6. O plano é armazenado no banco e a página Cadastro apresenta o botão **Acessar plano**.
7. O botão abre a página Atividades e expande o plano recém-gerado abaixo do card correspondente.
8. O conteúdo, o modelo e as versões anteriores permanecem disponíveis abaixo do card da atividade.

O plano inclui análise da atividade, prioridade e justificativa, carga diária sugerida, etapas de execução e recomendações. O tempo total é calculado a partir das etapas validadas.

## Observabilidade com Langfuse

O projeto pode usar Langfuse para acompanhar chamadas de inteligência artificial. A integração é ativada quando `LANGFUSE_PUBLIC_KEY` e `LANGFUSE_SECRET_KEY` estão configuradas.

A observabilidade ajuda a analisar as chamadas ao modelo, incluindo entradas, saídas, tokens e latência. Se as credenciais não estiverem configuradas, a aplicação usa o SDK da OpenAI sem a integração com Langfuse.

## Instalação e execução local

### Pré-requisitos

- Python instalado.
- Uma chave de API do provedor de IA configurado.
- Credenciais do Langfuse, caso queira utilizar a observabilidade.

### 1. Clonar o repositório

```bash
git clone https://github.com/guill2049/StudyFlow.git
cd StudyFlow
```

### 2. Criar um ambiente virtual

```bash
python -m venv .venv
```

Ative o ambiente virtual.

**Windows:**

```bash
.venv\Scripts\activate
```

**Linux ou macOS:**

```bash
source .venv/bin/activate
```

### 3. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 4. Configurar as variáveis de ambiente

Crie um arquivo `.env` a partir do modelo:

```bash
cp .env.example .env
```

No Windows, também é possível copiar o arquivo manualmente. Abra o `.env` e preencha as variáveis necessárias:

```env
LLM_API_KEY=sua_chave
LLM_BASE_URL=https://api.groq.com/openai/v1
LLM_MODEL=openai/gpt-oss-20b

LANGFUSE_PUBLIC_KEY=
LANGFUSE_SECRET_KEY=
LANGFUSE_BASE_URL=https://us.cloud.langfuse.com
```

`LLM_BASE_URL` e `LLM_MODEL` podem ser ajustados para outro provedor e modelo compatíveis. As credenciais do Langfuse são opcionais.

Não compartilhe sua chave de API nem as credenciais do Langfuse.

### 5. Executar a aplicação

Com o ambiente virtual ativado, execute:

```bash
streamlit run app.py
```

O Streamlit disponibilizará a aplicação no navegador, normalmente em:

```text
http://localhost:8501
```

## Segurança e boas práticas

- Credenciais são configuradas por variáveis de ambiente.
- O arquivo `.env` está excluído do versionamento pelo `.gitignore`.
- O banco de dados local está excluído do versionamento.
- Senhas nunca são armazenadas em texto puro; são derivadas com PBKDF2 e salt aleatório.
- As atividades pertencem a um usuário; a migração descarta registros legados sem proprietário identificável.
- A migração que adiciona propriedade por usuário apaga atividades e planos antigos cuja conta proprietária não pode ser determinada. Faça backup de `studyflow.db` antes de atualizar uma instalação com dados importantes.
- O arquivo SQLite no Community Cloud não deve ser considerado armazenamento persistente; use um serviço de banco externo para dados que precisem sobreviver reinicializações.
- Os dados são validados antes da persistência.
- As consultas ao SQLite usam parâmetros.
- O código separa interface, persistência e integração com IA.

Nunca publique o arquivo `.env` nem compartilhe credenciais de serviços externos.

## Possíveis evoluções

O StudyFlow possui uma estrutura que permite futuras expansões, como:

- Sincronização de dados em nuvem.
- Notificações sobre prazos próximos.
- Acompanhamento do progresso das etapas dos planos.
- Exportação dos planejamentos.
- Recuperação de senha.
- Migração do SQLite local para um serviço de banco persistente em produção.

## Objetivo acadêmico

O StudyFlow foi desenvolvido como um projeto acadêmico para aplicar conhecimentos de programação, desenvolvimento de aplicações, persistência de dados e integração com inteligência artificial.

Durante seu desenvolvimento, foram trabalhados conceitos de:

- Desenvolvimento de aplicações com Python.
- Organização modular de código.
- Manipulação de bancos de dados relacionais.
- Validação e estruturação de dados.
- Integração com APIs externas.
- Engenharia de prompts e uso de modelos generativos.
- Observabilidade de aplicações com inteligência artificial.
- Construção de interfaces e experiência do usuário.

## Licença

Este projeto foi desenvolvido para fins acadêmicos. Caso seja disponibilizado publicamente para reutilização ou distribuição, recomenda-se definir uma licença apropriada.

---

<p align="center">
  <strong>StudyFlow</strong><br>
  Organização, planejamento e inteligência para a rotina acadêmica.
</p>
