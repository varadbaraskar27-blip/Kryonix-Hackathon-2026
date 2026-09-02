# RAG App

## Project Report

📄 [Click here to view/download the Project Report (PDF)](https://drive.google.com/file/d/1yrxmbeIms4HOmDiy0fxks4rwXc-MNP1m/view?usp=drive_link)
A Retrieval-Augmented Generation (RAG) application built with **FastAPI**, **Qdrant**, **SentenceTransformers (BAAI/bge-m3)**, and **OpenRouter**.

## Features

- PDF/document ingestion
- Text chunking
- Vector embeddings
- Semantic search with Qdrant
- LLM response generation
- Streamlit UI

## Tech Stack

- Python
- FastAPI
- Qdrant
- SentenceTransformers
- Streamlit
- OpenRouter API

## Run locally

Clone the repository:
git clone https://github.com/parasbhupalkar/RAG_App.git

1. git clone (this repo)

2. create venv
   uv venv --python 3.12

3. activate
   .\.venv\Scripts\Activate.ps1

4. check version
   python --version ->3.12.x

5. sync files
   uv sync -> (if it gives error run uv lock then uv sync)

6. check if uvicorn exists
   uv run python -c "import uvicorn; print(uvicorn.**version**)"

if that works 7. uv run uvicorn main:app --reload

- once everything fixed on terminal one:
  cd ":\RAG_Agent"

.\.venv\Scripts\Activate.ps1

docker compose up -d

uv run uvicorn main:app --reload

- terminal two:
  cd "C:\Users\hp\OneDrive\Desktop\RAG_Agent"
  npx inngest-cli@latest dev -u http://127.0.0.1:8000/api/inngest

open link:
http://localhost:8288

| Service           | Address                 |
| ----------------- | ----------------------- |
| FastAPI           | `http://127.0.0.1:8000` |
| Inngest Dashboard | `http://localhost:8288` |
| Qdrant            | `http://localhost:6333` |
