import logging
from fastapi import FastAPI
import inngest
import inngest.fast_api
from openai import AsyncOpenAI
from dotenv import load_dotenv
import uuid
import os
import datetime
from openai import RateLimitError
from pydantic import BaseModel
from data_loader import load_and_chunk_pdf, embed_texts
from vector_db import QdrantStorage
from custom_types import (
    RAQQueryResult,
    RAGSearchResult,
    RAGUpsertResult,
    RAGChunkAndSrc,
)

# Use the project .env value even when an empty shell variable already exists.
load_dotenv(override=True)

inngest_client = inngest.Inngest(
    app_id="rag_app",
    logger=logging.getLogger("uvicorn"),
    is_production=False,
)


@inngest_client.create_function(
    fn_id="RAG: Ingest PDF",
    trigger=inngest.TriggerEvent(event="rag/ingest_pdf"),
)
async def rag_ingest_pdf(ctx: inngest.Context):

    def _load(ctx: inngest.Context):
        pdf_path = ctx.event.data["pdf_path"]
        source_id = ctx.event.data.get("source_id", pdf_path)

        chunks = load_and_chunk_pdf(pdf_path)

        return {
            "chunks": chunks,
            "source_id": source_id,
        }

    def _upsert(chunks_and_src: dict):
        chunks = chunks_and_src["chunks"]
        source_id = chunks_and_src["source_id"]

        chunk_texts = [chunk["text"] for chunk in chunks]
        vecs = embed_texts(chunk_texts)

        ids = [
            str(uuid.uuid5(uuid.NAMESPACE_URL, f"{source_id}:{i}"))
            for i in range(len(chunks))
        ]

        payloads = [
            {
                "source": source_id,
                "text": chunk_texts[i],
                "title": chunks[i].get("title"),
                "page": chunks[i].get("page"),
                "section": chunks[i].get("section"),
                "chunk_index": chunks[i].get("chunk_index"),
            }
            for i in range(len(chunks))
        ]

        QdrantStorage().upsert(ids, vecs, payloads)

        return {
            "ingested": len(chunks)
        }

    chunks_and_src = await ctx.step.run(
        "load-and-chunk",
        _load,
        ctx,
    )

    ingested = await ctx.step.run(
        "embed-and-upsert",
        _upsert,
        chunks_and_src,
    )

    return ingested

@inngest_client.create_function(
    fn_id="RAG: Query PDF AI",
    trigger=inngest.TriggerEvent(event="rag/query_pdf_ai")
)
async def rag_query_pdf_ai(ctx: inngest.Context):
    print("=== QUERY FUNCTION STARTED ===", flush=True)

    def _search(question: str, top_k: int = 5, source_id: str | None = None, ):
        try:
            print("SEARCH QUESTION:", question, flush=True)

            query_vec = embed_texts([question])[0]
            print("QUERY VECTOR LENGTH:", len(query_vec), flush=True)

            store = QdrantStorage()
            print("STORE CREATED", flush=True)

            found = store.search(query_vec, top_k, source_id=source_id, )
            print("RAW FOUND:", found, flush=True)

            contexts = [str(c) for c in found.get("contexts", [])]
            sources = [str(s) for s in found.get("sources", [])]
            evidence = list(found.get("evidence", []))

            result = {
                "contexts": contexts,
                "sources": sources,
                "evidence": evidence,
            }

            print("SEARCH RESULT:", result, flush=True)
            return result

        except Exception as e:
            import traceback
            traceback.print_exc()
            print("SEARCH EXCEPTION:", repr(e), flush=True)
            raise


    question = ctx.event.data["question"]
    top_k = int(ctx.event.data.get("top_k", 5))
    source_id = ctx.event.data.get("source_id")
    answer_language = ctx.event.data.get("answer_language", "English")

    found = _search(question, top_k, source_id)
    print("FOUND DIRECT:", found, flush=True)

    # A missing retrieval result is evidence of absence, not permission to
    # answer from model memory.
    if not found.get("evidence"):
        return {
            "answer": (
                "I do not have sufficient evidence in the loaded IP-SAKTI "
                "documents to answer that. Please narrow the question or add "
                "a relevant source.\n\nFor informational guidance; not a "
                "substitute for advice from a qualified IP/legal professional."
            ),
            "sources": [],
            "num_contexts": 0,
            "evidence": [],
        }

    context_block = "\n\n".join(
        "[Evidence {index}: {label}]\n{text}".format(
            index=index,
            label=" | ".join(
                part for part in [
                    item.get("title"),
                    f"page {item['page']}" if item.get("page") else None,
                    item.get("section"),
                    f"chunk {item['chunk_index']}" if item.get("chunk_index") else None,
                ] if part
            ),
            text=item.get("text", ""),
        )
        for index, item in enumerate(found.get("evidence", []), start=1)
    )

    user_content = (
        "Use the following context to answer the question.\n\n"
        f"Context:\n{context_block}\n\n"
        f"Question: {question}\n"
        f"Answer in {answer_language}."
    )

    # GROQ_API_KEY is the preferred name. Accept the existing project key as
    # a temporary compatibility fallback so a Groq `gsk_...` key works now.
    llm_key = os.getenv("GROQ_API_KEY") or os.getenv("OPENROUTER_API_KEY")
    using_groq = bool(llm_key and llm_key.startswith("gsk_"))
    client = AsyncOpenAI(
        api_key=llm_key,
        base_url=(
            "https://api.groq.com/openai/v1"
            if using_groq else "https://openrouter.ai/api/v1"
        ),
    )

    try:
        response = await client.chat.completions.create(
            # Confirmed available on the configured Groq account.
            model="qwen/qwen3.8-27b",

            messages=[
                {
                    "role": "system",
                    "content": (
                        "You are IP-SAKTI Sahayak, an Ayurveda and Indian IP-policy "
                        "evidence assistant. Answer factual, legal, regulatory, or "
                        "procedural claims only from the supplied evidence. Do not use "
                        "outside knowledge and never invent legal facts, citations, "
                        "pages, sections, dates, requirements, or conclusions. If the "
                        "evidence does not directly support an answer, say: 'I do not "
                        "have sufficient evidence in the loaded IP-SAKTI documents to "
                        "answer that.' Then invite the user to narrow the question or "
                        "add a source. Clearly distinguish 'What the sources say' from "
                        "a cautious 'Practical interpretation' when interpretation is "
                        "helpful. Mention jurisdiction or regime only when shown in the "
                        "evidence. Be concise, and end with: 'For informational guidance; "
                        "not a substitute for advice from a qualified IP/legal professional.'"
                    ),
                },
                {
                    "role": "user",
                    "content": user_content,
                },
            ],

            max_tokens=512,
            temperature=0.2,
        )

        choices = response.choices or []
        message = choices[0].message if choices and choices[0] else None
        answer = getattr(message, "content", None)

        if not answer:
            raise RuntimeError("The model returned an empty completion.")

    except Exception as e:
        print("LLM ERROR:", repr(e), flush=True)

        # Retrieval succeeded, so still give the user a useful grounded answer
        # rather than leaving the event/UI waiting on a provider failure.
        answer = (
            "The generation service is temporarily unavailable. Here is the "
            "most relevant retrieved evidence:\n\n"
            f"{found['contexts'][0]}\n\n"
            "For informational guidance; not a substitute for advice from a "
            "qualified IP/legal professional."
        )

    return {
        "answer": answer,
        "sources": found["sources"],
        "num_contexts": len(found["contexts"]),
        "evidence": found.get("evidence", []),
    }

app = FastAPI()


class DirectQuestion(BaseModel):
    question: str
    top_k: int = 5
    answer_language: str = "English"


@app.post("/ask")
async def ask_directly(request: DirectQuestion):
    """Fast judge-demo path: same retrieval and LLM, without waiting in the dev queue."""
    query_vec = embed_texts([request.question])[0]
    found = QdrantStorage().search(query_vec, request.top_k)

    if not found.get("evidence"):
        return {
            "answer": (
                "I do not have sufficient evidence in the loaded IP-SAKTI "
                "documents to answer that. Please narrow the question or add "
                "a relevant source.\n\nFor informational guidance; not a "
                "substitute for advice from a qualified IP/legal professional."
            ),
            "sources": [], "num_contexts": 0, "evidence": [],
        }

    context_block = "\n\n".join(
        f"[Evidence {index}: {item.get('title')} | {item.get('section') or 'chunk'}]\n{item.get('text', '')}"
        for index, item in enumerate(found["evidence"], start=1)
    )
    llm_key = os.getenv("GROQ_API_KEY") or os.getenv("OPENROUTER_API_KEY")
    using_groq = bool(llm_key and llm_key.startswith("gsk_"))
    client = AsyncOpenAI(
        api_key=llm_key,
        base_url="https://api.groq.com/openai/v1" if using_groq else "https://openrouter.ai/api/v1",
    )

    try:
        response = await client.chat.completions.create(
            model="qwen/qwen3.8-27b",
            messages=[
                {"role": "system", "content": (
                    "You are IP-SAKTI Sahayak. Answer only from the supplied "
                    "evidence. Do not invent legal facts or citations. If evidence "
                    "is insufficient, say so. Be concise and end with: For informational "
                    "guidance; not a substitute for advice from a qualified IP/legal professional."
                )},
                {"role": "user", "content": f"Evidence:\n{context_block}\n\nQuestion: {request.question}\nAnswer in {request.answer_language}."},
            ],
            max_tokens=512,
            temperature=0.2,
        )
        answer = response.choices[0].message.content
        if not answer:
            raise RuntimeError("Empty completion")
    except Exception as error:
        print("DIRECT LLM ERROR:", repr(error), flush=True)
        answer = (
            "The generation service is temporarily unavailable. Here is the most "
            f"relevant retrieved evidence:\n\n{found['contexts'][0]}\n\n"
            "For informational guidance; not a substitute for advice from a "
            "qualified IP/legal professional."
        )

    return {
        "answer": answer,
        "sources": found["sources"],
        "num_contexts": len(found["contexts"]),
        "evidence": found["evidence"],
    }

inngest.fast_api.serve(
    app,
    inngest_client,
    functions=[rag_ingest_pdf, rag_query_pdf_ai],
)
