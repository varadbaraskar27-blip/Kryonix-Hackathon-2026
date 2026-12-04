# 🚀 Kryonix – RAG Application | Hackathon 2026

An AI-powered **Retrieval-Augmented Generation (RAG)** application that allows users to retrieve relevant information from uploaded documents and generate context-aware responses using Large Language Models (LLMs).

The application combines semantic search, vector embeddings, document processing, and LLM-based response generation to provide more relevant and context-grounded answers.

## 📌 Project Overview

Traditional LLM applications may generate responses without referencing specific user-provided documents. This project addresses that limitation through a Retrieval-Augmented Generation pipeline.

Documents are processed, divided into smaller chunks, converted into vector embeddings, and stored in a vector database. When a user submits a query, the system retrieves relevant information and uses it as context for generating an answer.

## ✨ Key Features

- **Document Ingestion:** Upload and process PDF/documents.
- **Text Chunking:** Break documents into smaller, manageable text segments.
- **Vector Embeddings:** Generate semantic embeddings using BAAI/bge-m3.
- **Semantic Search:** Retrieve relevant document content using Qdrant.
- **AI-Powered Responses:** Generate context-aware answers using OpenRouter LLM APIs.
- **FastAPI Backend:** Handle application APIs and backend processing.
- **Streamlit Interface:** Interactive user interface for accessing the application.
- **Inngest Integration:** Workflow orchestration and background processing.

## 🛠️ Tech Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| FastAPI | Backend API development |
| Streamlit | User interface |
| Qdrant | Vector database |
| SentenceTransformers | Text embedding generation |
| BAAI/bge-m3 | Embedding model |
| OpenRouter | LLM API integration |
| Inngest | Workflow orchestration |
| Docker | Containerized services |
| UV | Python dependency and environment management |

## 🏗️ RAG Architecture

```text
        User Uploads Documents
                  |
                  v
          Document Ingestion
                  |
                  v
             Text Chunking
                  |
                  v
          Generate Embeddings
                  |
                  v
          Store in Qdrant
                  |
                  |
        User Submits a Query
                  |
                  v
          Query Processing
                  |
                  v
         Semantic Retrieval
                  |
                  v
       Retrieve Relevant Context
                  |
                  v
        OpenRouter LLM API
                  |
                  v
        Context-Aware Response
                  |
                  v
             User Interface
```

## 📂 Project Structure

```text
Kryonix-Hackathon-2026/
│
├── main.py
├── README.md
└── ... additional project files
```

*Note: The structure above highlights the main application entry point. Refer to the repository for the complete project files.*

## ⚙️ Installation & Setup

### Prerequisites

- Python 3.12
- Git
- Docker Desktop
- Node.js and npm
- UV package manager

### 1. Clone the Repository

```bash
git clone https://github.com/varadbaraskar27-blip/Kryonix-Hackathon-2026.git
```

```bash
cd Kryonix-Hackathon-2026
```

### 2. Create a Virtual Environment

```bash
uv venv --python 3.12
```

### 3. Activate the Environment

For Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 4. Verify Python Version

```bash
python --version
```

Ensure Python 3.12.x is being used.

### 5. Install Dependencies

```bash
uv sync
```

If dependency synchronization fails, try:

```bash
uv lock
uv sync
```

### 6. Start Required Services

Start Docker Desktop, then run:

```bash
docker compose up -d
```

### 7. Start the FastAPI Server

```bash
uv run uvicorn main:app --reload
```

### 8. Start Inngest Development Server

Open a second terminal and run:

```bash
npx inngest-cli@latest dev -u http://127.0.0.1:8000/api/inngest
```

Open the Inngest dashboard:

```text
http://localhost:8288
```

## 🌐 Application Endpoints

| Service | URL |
|---|---|
| FastAPI Backend | http://127.0.0.1:8000 |
| FastAPI Swagger Docs | http://127.0.0.1:8000/docs |
| Inngest Dashboard | http://localhost:8288 |
| Qdrant Dashboard | http://localhost:6333/dashboard |

## 📄 Project Report

The detailed project report explains the problem statement, proposed solution, technical approach, architecture, and implementation.

[View / Download Project Report (PDF)](https://drive.google.com/)

*Replace the link above with the actual project report URL.*

## 🚀 Future Enhancements

- Support for additional document formats.
- Improved document retrieval and ranking.
- Conversation history and multi-turn interactions.
- Source references and document citations in responses.
- User authentication and document management.
- Improved response accuracy and retrieval performance.
- Cloud deployment and scalability improvements.

## 🎯 Learning Outcomes

Through this project, we explored:

- Retrieval-Augmented Generation (RAG).
- Semantic search and vector databases.
- Text embedding models.
- LLM API integration.
- Backend API development using FastAPI.
- Document processing and chunking.
- Workflow orchestration.
- Building AI-powered applications.

## 👥 Team

**Team Kryonix**
MEMBERS:- 
Github :- https://github.com/varadbaraskar27-blip/
Github :- https://github.com/Manasvi1708
Github :- https://github.com/parasbhupalkar
Developed as part of **Kryonix Hackathon 2026**.

## 📌 Repository

GitHub: https://github.com/varadbaraskar27-blip/Kryonix-Hackathon-2026

---

⭐ If you find this project interesting, consider giving the repository a star!
