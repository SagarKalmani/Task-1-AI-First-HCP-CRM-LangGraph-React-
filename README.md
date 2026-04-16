# AI-First HCP CRM (LangGraph + React)

A state-of-the-art Healthcare Professional (HCP) CRM module designed with an **AI-First** philosophy. This system leverages a LangGraph agent to handle complex field representative workflows entirely through natural language, eliminating manual data entry.

## 🚀 Key Features

- **AI-Driven Data Entry**: The "Log Interaction" form is 100% read-only. Data is populated exclusively via the AI Assistant.
- **LangGraph Multi-Tool Agent**: A sophisticated state machine that reasons and acts using specialized pharmaceutical tools.
- **Glassmorphic UI**: High-end modern design built with React, Vanilla CSS, and Redux Toolkit.
- **Production-Grade Persistence**: Synchronized MySQL database backend for reliable data tracking.

## 🛠️ Tech Stack

- **Frontend**: React (Vite), Redux Toolkit, Lucide React (Icons).
- **Backend**: Python, FastAPI, SQLAlchemy.
- **AI Engine**: LangGraph Framework + Groq LLM (`gemma2-9b-it` / `llama-4-scout`).
- **Database**: MySQL.

## 🧠 LangGraph Tool Ecosystem

This agent utilizes 5 specialized tools to manage the CRM lifecycle:

1.  **`log_interaction`**: Extracts doctor names, encounter dates, discussion topics, and sentiment from natural speech to create new records.
2.  **`edit_interaction`**: Performs sub-field updates on existing records (e.g., "Change the name to Dr. Arjun").
3.  **`search_hcp`**: Performs semantic search across the doctor database by name, specialty, or territory.
4.  **`suggest_follow_ups`**: AI analysis of meeting context to recommend next steps (e.g., "Schedule follow-up in 2 weeks").
5.  **`delete_interaction`**: Safely removes erroneous logs from the system on command.

## ⚙️ Installation & Setup

### 1. Backend Setup
```bash
cd backend
python -m venv venv
source venv/Scripts/activate
pip install -r requirements.txt
```

### 2. Environment Configuration
Create a `.env` in the `backend` folder:
```env
GROQ_API_KEY=your_key_here
LLM_MODEL=meta-llama/llama-4-scout-17b-16e-instruct
DATABASE_URL=mysql+aiomysql://root:@localhost:3306/hcp_crm
DATABASE_URL_SYNC=mysql+pymysql://root:@localhost:3306/hcp_crm
```

### 3. Database Initialization
```bash
python seed.py
uvicorn app.main:app --reload
```

### 4. Frontend Setup
```bash
cd frontend
npm install
npm run dev
```

## 🎬 Demo Workflow

1.  **AI Logging**: Tell the chat: *"I met Dr. Smith today and shared the PulmoFlex brochure. He was very positive."*
2.  **Autopopulate**: Watch the form on the left fill instantly.
3.  **Refinement**: Tell the chat: *"Actually, it was Dr. John, not Dr. Smith."*
4.  **Confirmation**: Observe the form field update live via Redux without any manual typing.