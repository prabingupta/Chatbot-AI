# 🤖 AI Chatbot

A full-stack AI chatbot built with Django REST Framework and React, supporting multiple AI providers with automatic fallback.

## ✨ Features

- 💬 Real-time AI chat with conversation history
- 🌐 Multi-language support (English & Nepali)
- 🔄 Multi-provider AI fallback: Groq → Gemini → OpenAI → Mock
- 🔐 JWT authentication (register, login, logout)
- 📄 Document upload & AI-powered Q&A
- 🗂️ Chat session management
- 🌙 Dark mode UI

## 🛠️ Tech Stack

**Backend:** Django, Django REST Framework, PostgreSQL, JWT  
**Frontend:** React, TailwindCSS  
**AI Providers:** Groq (Llama 3.3 70B), Google Gemini, OpenAI

## 🚀 Getting Started

### Prerequisites
- Python 3.11+
- Node.js 18+
- PostgreSQL

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file in the project root:

```env
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
DB_NAME=chatbot_db
DB_USER=your_db_user
DB_PASSWORD=your_db_password
DB_HOST=localhost
DB_PORT=5432
GROQ_API_KEY=your_groq_key
GEMINI_API_KEY=your_gemini_key
```

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

### Frontend Setup

```bash
cd frontend
npm install
npm start
```

Visit `http://localhost:3000`

## 🔑 Free API Keys

| Provider | Free Tier | Link |
|----------|-----------|------|
| Groq | 14,400 req/day | https://console.groq.com |
| Gemini | 1,500 req/day | https://aistudio.google.com/app/apikey |

## 🐳 Docker

```bash
docker-compose up --build
```

## 📝 License

MIT
