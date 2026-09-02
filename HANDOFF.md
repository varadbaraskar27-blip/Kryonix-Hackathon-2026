# HANDOFF.md — IP-SAKTI Sahayak

## Situation
We have roughly one hour to convert the existing working RAG app into a convincing SIH MVP for:

**IP-SAKTI RAG Assistant — SIH26045**

Problem essence: a retrieval-augmented Q&A chatbot that searches a sample set of IP/patent-policy documents and grounds its answers in retrieved text.

## Primary Objective
Do NOT build a new RAG system.

Take the existing RAG application and make the smallest set of changes required to make it look and behave like an **IP-SAKTI Sahayak** domain assistant.

## Working-Baseline Assumption
The existing project already contains the core RAG flow and has used:
- Streamlit UI
- FastAPI/backend pieces
- LlamaIndex utilities
- Qdrant vector search
- OpenRouter-compatible generation
- BAAI/bge-m3 embeddings

Use the actual repository implementation as the authority if it differs from this summary.

## What Must Be Demonstrable
**Question → retrieval → grounded generation → citations**

Everything else is secondary.

## Must-Have Changes
### 1. Domain prompt
Replace generic assistant behavior with IP-SAKTI behavior.

Required prompt constraints:
- answer from retrieved evidence;
- do not invent legal facts;
- state when evidence is insufficient;
- distinguish source-backed facts from interpretation;
- be concise and practical;
- mention jurisdiction/regime when relevant;
- include a short informational/legal disclaimer.

### 2. Source citations
Every answer should expose at least:
- source/document title
- page/section/chunk identifier when available

Do not create fake page numbers or citations.

If metadata is currently lost, fix the narrowest point in the pipeline where it is lost.

### 3. Sample IP/Ayurveda corpus
Use a small curated set rather than a large crawl.

Prefer authoritative or clearly labeled documents related to:
- patents/IP policy
- traditional knowledge
- GI/trademarks where useful
- biodiversity-related requirements
- Ayurveda/AYUSH IP context
- relevant international IP guidance if available

The demo must only ask questions that the corpus can answer.

### 4. UI rebrand
Make the app immediately read as IP-SAKTI Sahayak.

Minimum UI:
- application name/logo treatment
- one-line description
- chat area
- source cards/expanders below answers
- 3–5 example questions
- optional language selector
- small disclaimer

Do not spend the remaining hour rebuilding the entire design system.

### 5. Multilingual response (low risk only)
Prefer an answer-language selector or prompt-based multilingual output.

Do not translate and re-index the full corpus.

## Nice-to-Have Only If Already Easy
- jurisdiction/regime filter
- “Why this answer?” / retrieved snippets expander
- confidence or evidence indicator
- recent-source/date display
- chat history polish

Skip these if they threaten the core demo.

## Explicitly Out of Scope
- new vector database
- new LLM orchestration framework
- autonomous multi-agent architecture
- graph database integration
- live legal research/search across the internet
- huge document ingestion pipeline
- authentication
- production deployment hardening
- sophisticated analytics/dashboard
- full legal advice engine

## Graphify Usage
Graphify is for codebase orientation only.

When `graphify-out/graph.json` exists:
1. query the graph for the retrieval/generation/UI entry points;
2. inspect those files;
3. patch only the necessary locations.

Do not make Graphify part of the runtime unless it is already part of the application.

## Recommended Execution Order (≈ 60 min)
### 0–10 min: Verify baseline
- run the current app;
- make one query;
- identify ingestion, retrieval, generation, and UI files.

### 10–25 min: Fix evidence/citations
- confirm source metadata;
- ensure retrieved documents/chunks retain metadata;
- expose source title + page/section in UI.

### 25–40 min: Domain adaptation
- change system prompt;
- add IP-SAKTI examples;
- add disclaimer;
- load only the required sample corpus.

### 40–50 min: UI polish
- branding;
- clean source cards;
- language selector if low-risk;
- empty/loading/error states.

### 50–60 min: Demo hardening
Test:
1. a straightforward retrieval question;
2. a question requiring synthesis across two sources;
3. an unsupported question to verify the assistant does not hallucinate.

Then stop changing architecture.

## Demo Script
A strong 2-minute path:

1. Open IP-SAKTI Sahayak.
2. Show a sample question about IP protection for an Ayurveda product.
3. Ask it and point out the answer is grounded in retrieved documents.
4. Expand the Sources section and show document/page evidence.
5. Ask a second question involving a different IP regime or biodiversity/TK.
6. Switch answer language if implemented.
7. Ask one unsupported question and show the assistant honestly reports insufficient evidence.

## Acceptance Checklist
- [ ] Existing app still starts.
- [ ] Retrieval still works.
- [ ] No unnecessary architecture changes.
- [ ] IP-SAKTI branding is visible.
- [ ] Sample domain corpus is loaded.
- [ ] Source metadata survives retrieval.
- [ ] Citations appear in the UI.
- [ ] Answers are explicitly grounded in retrieved context.
- [ ] Unsupported questions are not confidently hallucinated.
- [ ] Disclaimer is visible.
- [ ] At least 3 demo questions work.
- [ ] Final demo is stable.

## Final Instruction to the Next Agent
Be conservative.

Before touching code, inspect what already works. Choose the smallest change that proves the requirement. Do not create parallel implementations. Do not refactor for elegance. Do not replace working infrastructure.

The success criterion is a polished, believable **working IP-SAKTI RAG MVP**, not a large codebase.
