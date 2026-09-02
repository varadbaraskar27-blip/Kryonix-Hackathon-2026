# Graph Report - RAG_Agent  (2026-09-02)

## Corpus Check
- cluster-only mode — file stats not available

## Summary
- 29 nodes · 45 edges · 5 communities
- Extraction: 91% EXTRACTED · 9% INFERRED · 0% AMBIGUOUS · INFERRED: 4 edges (avg confidence: 0.9)
- Token cost: 0 input · 0 output

## Graph Freshness
- Built from commit: `72b44259`
- Run `git rev-parse HEAD` and compare to check if the graph is stale.
- Run `graphify update .` after code changes (no API cost).

## Community Hubs (Navigation)
- QdrantStorage
- main.py
- get_inngest_client
- streamlit_app.py
- send_rag_ingest_event

## God Nodes (most connected - your core abstractions)
1. `QdrantStorage` - 7 edges
2. `get_inngest_client()` - 5 edges
3. `rag_ingest_pdf()` - 4 edges
4. `rag_query_pdf_ai()` - 4 edges
5. `fetch_runs()` - 3 edges
6. `send_rag_ingest_event()` - 3 edges
7. `RAGChunkAndSrc` - 2 edges
8. `RAGSearchResult` - 2 edges
9. `RAGUpsertResult` - 2 edges
10. `RAQQueryResult` - 2 edges

## Surprising Connections (you probably didn't know these)
- `rag_ingest_pdf()` --uses--> `QdrantStorage`  [INFERRED]
  main.py → vector_db.py
- `rag_query_pdf_ai()` --uses--> `QdrantStorage`  [INFERRED]
  main.py → vector_db.py

## Import Cycles
- None detected.

## Communities (5 total, 0 thin omitted)

### Community 0 - "QdrantStorage"
Cohesion: 0.28
Nodes (5): Context, create_function, rag_ingest_pdf(), rag_query_pdf_ai(), QdrantStorage

### Community 1 - "main.py"
Cohesion: 0.39
Nodes (6): RAGChunkAndSrc, RAGSearchResult, RAGUpsertResult, RAQQueryResult, embed_texts(), load_and_chunk_pdf()

### Community 2 - "get_inngest_client"
Cohesion: 0.50
Nodes (4): cache_resource, Inngest, get_inngest_client(), send_rag_query_event()

### Community 3 - "streamlit_app.py"
Cohesion: 0.83
Nodes (3): fetch_runs(), _inngest_api_base(), wait_for_run_output()

### Community 4 - "send_rag_ingest_event"
Cohesion: 0.67
Nodes (3): Path, save_uploaded_pdf(), send_rag_ingest_event()

## Suggested Questions
_Questions this graph is uniquely positioned to answer:_

- **Why does `QdrantStorage` connect `QdrantStorage` to `main.py`?**
  _High betweenness centrality (0.212) - this node is a cross-community bridge._
- **Why does `get_inngest_client()` connect `get_inngest_client` to `streamlit_app.py`, `send_rag_ingest_event`?**
  _High betweenness centrality (0.141) - this node is a cross-community bridge._
- **Why does `rag_ingest_pdf()` connect `QdrantStorage` to `main.py`?**
  _High betweenness centrality (0.067) - this node is a cross-community bridge._
- **Are the 2 inferred relationships involving `QdrantStorage` (e.g. with `rag_ingest_pdf()` and `rag_query_pdf_ai()`) actually correct?**
  _`QdrantStorage` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Are the 2 inferred relationships involving `rag_ingest_pdf()` (e.g. with `main.py` and `QdrantStorage`) actually correct?**
  _`rag_ingest_pdf()` has 2 INFERRED edges - model-reasoned connections that need verification._
- **Are the 2 inferred relationships involving `rag_query_pdf_ai()` (e.g. with `main.py` and `QdrantStorage`) actually correct?**
  _`rag_query_pdf_ai()` has 2 INFERRED edges - model-reasoned connections that need verification._