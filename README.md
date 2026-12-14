# 📝 Paper Analyzer AI

Uma aplicação web moderna desenvolvida para a análise de artigos científicos e trabalhos de trilhas de ferramentas (*Tool Track*) com alta precisão. Utilizando a **OpenAI Responses API**, em caráter experimental, e o avançado modelo **gpt-6-luna**, a ferramenta automatiza o rigoroso fluxo de revisão em seis etapas normalmente realizado por comitês de conferências.

## 🚀 Principais funcionalidades

- **Pipeline sequencial de análise**: fluxo automatizado de seis etapas:
  1. 📄 **Resumo técnico**: extração detalhada do tema, objetivo, metodologia e resultados.
  2. 👥 **Avaliação para os autores**: comentários críticos baseados em skills científicas específicas.
  3. 🏛️ **Avaliação para o comitê**: análise técnica confidencial para apoiar decisões editoriais.
  4. 🖋️ **Resumos executivos**: síntese geral das avaliações produzidas.
- **Skills científicas contextuais**: integra o conteúdo do PDF a diretrizes de avaliação personalizadas (*Skills*) por meio dos Vector Stores da OpenAI.
- **Observabilidade completa**: registro em tempo real de cada requisição, resposta e erro da API para máxima transparência.
- **Arquitetura segura**: autenticação baseada em JWT e armazenamento local dos dados.
- **Interface e experiência de usuário premium**: interface elegante construída com Flask e Bootstrap 5.3, com persistência dos modos claro e escuro e acompanhamento dinâmico do progresso.

## 🛠️ Tecnologias utilizadas

| Camada | Tecnologias |
| :--- | :--- |
| **Backend** | Python 3.13, FastAPI, SQLAlchemy, Uvicorn |
| **Frontend** | Flask, Bootstrap 5.3, JavaScript, FontAwesome |
| **Banco de dados** | SQLite (armazenamento local) |
| **Mecanismo de IA** | OpenAI Responses API (**gpt-6-luna**) |
| **Gerenciamento de processos** | UV (gerenciador rápido de pacotes Python) |

## 📂 Estrutura do projeto

```bash
.
├── backend/            # Núcleo FastAPI, modelos e lógica de análise
│   ├── app/            # Diretório principal da aplicação
│   │   ├── api/        # Endpoints REST
│   │   ├── services/   # Pipeline de IA e lógica de arquivos (principal: openai_service.py)
│   │   └── db/         # Modelos e migrações SQLAlchemy
│   └── storage/        # Armazenamento local persistente de PDFs e resultados
├── frontend/           # Camada de apresentação Flask
│   ├── static/         # Arquivos CSS, JavaScript e imagens
│   └── templates/      # Layouts e páginas Jinja2
└── README.md           # Documentação
```

## ⚙️ Instalação e configuração

Usuários autenticados podem alterar a senha pelo menu **Alterar senha**, informando a senha atual. Novas senhas devem ter pelo menos 8 caracteres e até 72 bytes UTF-8. Após a troca, é necessário entrar novamente neste navegador. Tokens já emitidos em outras sessões permanecem válidos até expirarem.

### Pré-requisitos

- Bash, Python 3, `curl`, `lsof` e [uv](https://github.com/astral-sh/uv).
- Chave da API da OpenAI.

### 1. Configuração

Crie um arquivo `.env` na raiz do projeto ou configure as variáveis de ambiente. Utilize os exemplos em `backend/.env.example` e `frontend/.env.example` como referência; configure adequadamente `OPENAI_API_KEY`, `OPENAI_MODEL`, `OPENAI_SUMMARY_MODEL`, `JWT_SECRET_KEY` e `FLASK_SECRET_KEY`. Nunca inclua credenciais em commits.

### 2. Iniciar os dois serviços

```bash
./iniciar.sh
```

O script verifica as portas 8000 e 5001, sincroniza cada ambiente com seu arquivo de bloqueio de dependências, verifica a configuração e a integridade do SQLite e inicia o backend antes do frontend. A primeira sincronização pode exigir acesso à rede.

Os bancos de dados existentes são preservados; o backend inicializa tabelas ausentes e aplica o ajuste de compatibilidade de esquema já existente. Atualmente, o script oferece suporte apenas a bancos SQLite baseados em arquivos. Ele não testa remotamente as credenciais da OpenAI nem o acesso aos modelos.

Acesse `http://127.0.0.1:5001` e pressione **Ctrl+C** no terminal para encerrar os dois serviços. Para iniciar manualmente, execute os comandos a seguir em terminais separados.

### Backend

```bash
cd backend
uv sync
uv run python main.py
```

*A API estará disponível em `http://localhost:8000/docs`.*

### Frontend

```bash
cd frontend
uv sync
uv run python app.py
```

*O painel estará disponível em `http://localhost:5001`.*

## 🛡️ Confiabilidade e inovação

- **Lógica conversacional recursiva**: implementa um mecanismo recursivo de busca para lidar com identificadores dinâmicos `conv_` da OpenAI.
- **Operações atômicas**: garante a consistência do estado do banco de dados mesmo quando etapas da API falham.
- **Datas seguras**: tratamento automático de fusos horários locais do usuário para registros precisos de upload.

## ⚖️ Licença

Uso interno / Projeto de pesquisa.
