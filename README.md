# Discord RAG FAQ Chatbot (Weeks 1–3)


![Python](https://img.shields.io/badge/python-3.10-blue)
![Build](https://img.shields.io/badge/build-passing-brightgreen)
![License](https://img.shields.io/badge/license-MIT-blue)


## Project Overview

This project implements a **Discord-based Retrieval-Augmented Generation (RAG) chatbot** that answers questions strictly from an internal knowledge base for an AI Bootcamp and Internship program.

Unlike a standard LLM chatbot, this system retrieves relevant context before generating answers, ensuring **accuracy, faithfulness, and zero hallucination**. The bot is deployed on Discord, providing a real-world conversational interface for interns to ask questions and receive grounded responses from curated documents.

---

## What is a RAG Bot?

A **Retrieval-Augmented Generation (RAG)** system enhances a Large Language Model (LLM) by supplying it with retrieved, relevant context from a knowledge base **before answer generation**.

---

## RAG Workflow

1. User asks a question in Discord.
2. Question is converted into an embedding.
3. Vector search retrieves relevant document chunks.
4. Retrieved context is appended to the prompt.
5. LLM generates an answer using **only the provided context**.

This design minimizes hallucination and ensures answers are traceable to source documents.

---

## Repository Structure

discord-rag-faq-bot/
├── backend/
│ ├── ingest.py # Document ingestion pipeline
│ ├── rag_service.py # Core RAG logic
│ ├── main.py # FastAPI backend
│ ├── test_vector.py # Vector store validation
│ ├── utils/
│ │ └── logger.py # Centralized logging
│ └── vectorstore/
│ ├── index.faiss # Legacy FAISS index
│ └── index.pkl # Legacy metadata store
├── bot/
│ └── discord_bot.py # Discord bot interface
├── data/
│ └── documents/
│ └── rag_faq.md # Knowledge base
├── Dockerfile
├── .dockerignore
├── requirements.txt
├── .gitignore
└── README.md


**Note:** Production uses **MongoDB Atlas Vector Search**. FAISS files are legacy local experimentation artifacts.

---

## Backend Architecture

The backend bridges Discord with the RAG logic.

### Core Components:

- **FastAPI API layer** (`main.py`)
- **RAG service** (`rag_service.py`)
- **MongoDB Atlas Vector Search integration**
- **Centralized logging and error handling**
- **Dockerized deployment**

### API Endpoints:

| Endpoint         | Purpose                                    |
|-----------------|--------------------------------------------|
| `/api/rag-query` | Accepts user queries and returns RAG answers |
| `/health`        | Health check endpoint                       |

### Logging & Observability:

- Centralized logging (`INFO`, `WARNING`, `ERROR`)
- Logs include request flow, query content, and processing steps
- Request-level timing for performance monitoring

---

## Frontend (Discord UX)

### Bot Invocation

Users interact by mentioning the bot or using commands like "!ask" at the start.
For a sample UI, it has been tested on Streamlit (discord-rag-bot/streamlit_app.py).
 **Example**

```text
!ask What is the AI Bootcamp?
```
### Response Design
* Clean, concise replies
* Answers strictly from internal documents
* Future enhancement: Discord embeds for richer formatting

### Loading & Error States

* Discord typing indicator while processing
* Graceful error messages if retrieval fails

### Feedback Collection (Planned)

* 👍 / 👎 reactions added to responses
* Feedback sent to backend for future evaluation

### User Experience Principles

* Transparency: Answers only from provided documents
* Trust: No fabricated information
* Simplicity: Natural Discord conversation flow
* Feedback-driven improvement

---

## Setup and Run (Local)

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```
### 2. Ingest Documents
```bash
python backend/ingest.py
```

### 3. Start Backend & Bot

#### Option A: Run separately

```bash
uvicorn backend.main:app --reload
python bot/discord_bot.py
```

#### Option B: Run with unified run.py

```bash
python run.py
```
- “run.py starts both FastAPI and Discord bot together…” → capitalize: **`Run.py`**.  

## Environment Variables
- Create a .env file with:
```bash
DISCORD_BOT_TOKEN=your_discord_token
LLM_Key=your_llm_key
MONGO_URI=your_mongo_uri
BACKEND_URL=http://localhost:8000
```
On Render, set the same variables in the dashboard instead of .env.

## Docker Deployment

### Build Docker Image

```bash
docker build -t discord-rag-backend .
```

### Run Container

```bash
docker run -p 8000:8000 --env-file .env discord-rag-backend
```
Render will run python run.py automatically. Ensure environment variables are configured.

---

## Future Improvements

* Slash commands for structured queries
* Feedback analytics dashboard
* RAG evaluation metrics (precision, faithfulness)
* Advanced monitoring and metrics dashboards

---

## Conclusion

This project demonstrates a complete end-to-end RAG system integrated with Discord, showcasing strong backend architecture, retrieval-based AI, and conversational UX. The implementation emphasizes correctness, scalability, and deployment readiness.


## Architecture Diagram

![Architecture](docs/RAG Architecture Diagram.drawio.png)

---
### 4. **Screenshots Section:**

data/docs/screenshots section

### Discord Bot Response

![Discord Bot Response Screen Shot](docs/discord_bot.png)

### Backend Running

![Backend](docs/backend_running.png)

---

**Author:** AI Engineering Intern (Nayyab Zahra)
