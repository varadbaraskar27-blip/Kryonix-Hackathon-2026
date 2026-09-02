# AGENTS.md — IP-SAKTI RAG MVP

## Mission
Adapt the existing RAG application into the **IP-SAKTI Sahayak** MVP described by SIH reference **SIH26045**.

The winning strategy for the remaining time is **minimal, demonstrable change**: preserve the working RAG pipeline and improve only the domain layer, answer grounding/citations, and UI presentation needed to prove the IP/patent-policy use case.

## Non-Negotiable Rule: Preserve the Working RAG
- Do **not** rewrite the retrieval pipeline, vector database layer, ingestion pipeline, or app architecture unless a change is required to make the MVP work.
- Reuse existing files, functions, dependencies, environment variables, and UI patterns.
- Prefer small patches over new abstractions.
- Do not introduce a new framework, agent architecture, graph database, or orchestration layer during the MVP window.
- Do not spend time polishing code that is unrelated to the demo path.

## Expected Existing Stack
Treat the current project as the source of truth. The known baseline uses:
- Python
- FastAPI/backend components
- LlamaIndex retrieval utilities
- Qdrant vector database
- Streamlit frontend
- OpenRouter-compatible LLM access
- BAAI/bge-m3 embeddings (1024 dimensions)

Do not replace these unless the current code proves they cannot support the MVP.

## IP-SAKTI MVP Target
The app should visibly demonstrate this end-to-end flow:

**User question → retrieve relevant IP/patent-policy text → grounded answer → source citations → useful follow-up**

The domain framing should cover Ayurveda/IP examples such as:
- patents
- geographical indications (GI)
- trademarks
- copyright/designs where relevant
- traditional knowledge (TK)
- biodiversity-related requirements
- national vs international guidance

The MVP does NOT need to implement a complete legal research platform.

## Priority Order
Work in this order and stop when the demo path is solid:

1. **Confirm the app runs end-to-end.**
2. **Load a small, high-quality IP/AYUSH/Ayurveda document set.**
3. **Ensure every answer can show where it came from.**
4. **Tune the system prompt so answers stay grounded in retrieved text.**
5. **Make the Streamlit UI look clearly like IP-SAKTI Sahayak.**
6. **Add multilingual input/output only if it can be done with a tiny, low-risk change.**
7. **Add one or two strong demo affordances (example questions, source cards, regime filter).**

## Retrieval Rules
- Retrieve before generating. Never answer domain-specific questions from model memory when relevant documents are available.
- Preserve source metadata through chunking and retrieval.
- Every substantive answer should expose source title/document and page/section/chunk information when available.
- Prefer a small number of strong chunks over a large noisy context.
- Avoid duplicate chunks from the same document where possible.
- Do not fabricate citations, document names, page numbers, laws, sections, dates, or policy requirements.

## Answering Rules
Use the following behavior in the answer prompt:

1. Answer only from the supplied/retrieved evidence for factual/legal/regulatory claims.
2. Clearly separate **what the source says** from **practical interpretation**.
3. If the evidence is insufficient, say so and ask the user to narrow the question or provide a source.
4. Never invent a legal conclusion.
5. For procedural guidance, prefer a concise ordered explanation.
6. Surface uncertainty when documents conflict or are outdated.
7. Add a lightweight disclaimer such as: “For informational guidance; not a substitute for advice from a qualified IP/legal professional.”

## Source/Citation UX
The UI should make evidence obvious without requiring the user to inspect raw chunks.

Recommended answer structure:

**Answer**
2–5 short paragraphs or bullets.

**Sources**
- Document title — page/section if known
- Document title — page/section if known

Optionally include a collapsible “Retrieved context” section for judges/debugging, but keep it secondary to the polished answer.

## Demo Questions
Seed the UI with 3–5 example questions that exercise retrieval, for example:
- “What IP protection options are relevant for an Ayurvedic formulation?”
- “What is the difference between a patent and protection of traditional knowledge?”
- “Which sources discuss biodiversity-related obligations?”
- “How does a GI differ from a trademark for an Ayurveda-related product?”
- “Summarize the relevant guidance in simple language.”

Only use questions that the loaded documents can actually answer.

## Data Strategy for the MVP
Quality > quantity.

Use a small sample corpus with authoritative or clearly labeled documents. Preserve:
- title
- source/publisher
- document type
- jurisdiction/regime
- date/year when available
- page number/section when available
- original file name/path

Do not scrape a large web corpus during the final hour.

## Multilingual Strategy
Do not build a full translation subsystem unless the existing LLM call already supports it reliably.

Lowest-risk MVP behavior:
- detect the requested language from the question or provide a language selector;
- instruct the LLM to answer in that language;
- keep citations/source titles intact;
- keep retrieved source text in the original language.

Do not translate the corpus at ingestion time for this MVP.

## Graphify Rule
A Graphify output is useful for **understanding and navigating the codebase**, not a reason to redesign the application.

When `graphify-out/graph.json` exists and the task concerns code structure:
- run a focused Graphify query first;
- inspect the smallest relevant path/files;
- modify only those files needed for the requested outcome.

Do NOT add Graphify as a runtime dependency unless the existing project already uses it at runtime.

## Change Discipline
Before editing:
- inspect current file structure;
- identify the existing ingestion, retrieval, generation, and UI entry points;
- choose the minimum set of files.

After editing:
- run the smallest meaningful smoke test;
- verify one retrieval question and one citation path;
- fix only blockers.

Avoid:
- broad renames
- dependency upgrades
- formatting the entire repository
- moving folders without necessity
- replacing Qdrant/LLM/embedding providers
- introducing microservices
- adding tests that do not protect the demo path

## Suggested Minimal File-Level Changes
The exact filenames must be confirmed from the current repository. Likely change categories are:

- **System/prompt file:** change generic RAG behavior to IP-SAKTI grounded guidance.
- **Metadata/data loader:** ensure source metadata survives ingestion.
- **Streamlit app:** rebrand, example questions, language selector, source cards, disclaimer.
- **Response model/helper:** expose citations/source metadata if currently hidden.
- **Document corpus:** add the small IP/patent-policy sample set.

Do not create duplicate “v2” versions of existing modules.

## Definition of Done
The MVP is done when a judge can:
1. open the app;
2. understand that it is an Ayurveda/IP assistant within a few seconds;
3. ask a question;
4. see an answer grounded in retrieved text;
5. see the supporting sources/citations;
6. try another example question;
7. optionally switch response language.

A flashy UI without trustworthy citations is not considered done.
