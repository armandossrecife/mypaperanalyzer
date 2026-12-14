# 📝 Paper Analyzer AI

A modern web application designed for high-precision scientific paper and tool track analysis. Leveraging the experimental **OpenAI Responses API** and the cutting-edge **gpt-5-mini** model, this tool automates the rigorous 6-step review pipeline typically performed by conference committees.

## 🚀 Key Features

- **Sequential Analysis Pipeline**: Automated 6-step workflow:
  1. 📄 **Technical Summary**: Deep extraction of theme, objective, methodology, and results.
  2. 👥 **Authors Review**: Critical feedback based on specific scientific skills.
  3. 🏛️ **Committee Review**: Confidential technical evaluation for editorial decisions.
  4. 🖋️ **Executive Summaries**: High-level synthesis of all group reviews.
- **Contextual Scientific Skills**: Integrates PDF content with custom-defined evaluation guidelines (Skills) via OpenAI Vector Stores.
- **Full Observability**: Real-time logging of every API Request/Response/Error for maximum transparency.
- **Secure Architecture**: JWT-based authentication with local-first data storage.
- **Premium UI/UX**: Sleek interface built with Flask and Bootstrap 5.3, featuring persistence for dark/light mode and dynamic progress tracking.

## 🛠️ Technology Stack

| Layer | Technologies |
| :--- | :--- |
| **Backend** | Python 3.13, FastAPI, SQLAlchemy, Uvicorn |
| **Frontend** | Flask, Bootstrap 5.3, Javascript, FontAwesome |
| **Database** | SQLite (Local storage) |
| **AI Engine** | OpenAI Responses API (**gpt-5-mini**) |
| **Process Management** | UV (Fast Python package manager) |

## 📂 Project Structure

```bash
.
├── backend/            # FastAPI Core, Models & Analysis Logic
│   ├── app/            # Main application directory
│   │   ├── api/        # REST Endpoints
│   │   ├── services/   # AI Pipeline & File Logic (Key: openai_service.py)
│   │   └── db/         # SQLAlchemy Models & Migrations
│   └── storage/        # Local persistent storage for PDFs and Outputs
├── frontend/           # Flask Presentation Layer
│   ├── static/         # CSS/JS/Image assets
│   └── templates/      # Jinja2 Layouts & Pages
└── README.md           # Documentation
```


## ⚙️ Installation & Setup

Usuários autenticados podem alterar a senha pelo menu **Alterar senha**, informando a senha atual. Novas senhas devem ter pelo menos 8 caracteres e até 72 bytes UTF-8. Após a troca, é necessário entrar novamente neste navegador. Tokens já emitidos em outras sessões permanecem válidos até expirarem.

### Prerequisites
- Bash, Python 3, `curl`, `lsof` and [uv](https://github.com/astral-sh/uv)
- OpenAI API Key

### 1. Configuration
Create a root `.env` or configure the environment variables. Use the examples in `backend/.env.example` and `frontend/.env.example` as references; set `OPENAI_API_KEY`, `OPENAI_MODEL`, `OPENAI_SUMMARY_MODEL`, `JWT_SECRET_KEY` and `FLASK_SECRET_KEY` appropriately. Never commit credentials.

### 2. Start both services
```bash
./iniciar.sh
```
The script checks ports 8000 and 5001, synchronizes each environment with its lockfile, checks configuration and SQLite integrity, and starts the backend before the frontend. The first synchronization can require network access. Existing databases are preserved; the backend initializes missing tables and applies its existing schema compatibility adjustment. The script currently supports file-based SQLite databases only. It does not test OpenAI credentials or model access remotely.

Open `http://127.0.0.1:5001` and press **Ctrl+C** in the terminal to stop both services. For manual startup, run the following in separate terminals:

### Backend
```bash
cd backend
uv sync
uv run python main.py
```
*API will be available at `http://localhost:8000/docs`*

### Frontend
```bash
cd frontend
uv sync
uv run python app.py
```
*Dashboard will be available at `http://localhost:5001`*

## 🛡️ Reliability & Innovation
- **Recursive Conversational Logic**: Implements a unique recursive scanner to handle dynamic OpenAI `conv_` IDs.
- **Atomic Operations**: Ensures database state is consistent even if API steps fail.
- **Safe Dates**: Automatic handling of user-local timezones for accurate upload records.

## ⚖️ License
Internal Use / Research Project.
