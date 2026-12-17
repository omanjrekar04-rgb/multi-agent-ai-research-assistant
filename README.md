# Multi-Agent AI Research Assistant

A stateful multi-agent research assistant built with **Python, LangGraph, FastAPI, ChromaDB, and Groq API** featuring **Human-in-the-Loop (HITL)** approval.

## Architecture
1. **Researcher Agent:** Queries relevant context from ChromaDB (RAG).
2. **Writer Agent:** Generates a structured summary using Groq (`qwen/qwen3.8-27b`).
3. **Human Review:** Workflow pauses via LangGraph `interrupt_before` for approval or feedback via FastAPI.

## Setup & Run
1. Install dependencies: `pip install -r requirements.txt`
2. Add your `GROQ_API_KEY` in a `.env` file.
3. Ingest data: `python ingest.py`
4. Start server: `uvicorn main:app --reload`
5. Open Swagger UI: `http://127.0.0.1:8000/docs`