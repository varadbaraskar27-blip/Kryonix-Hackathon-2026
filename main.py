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
from data_loader import load_and_chunk_pdf, embed_texts
from vector_db import QdrantStorage
from custom_types import (
    RAQQueryResult,
    RAGSearchResult,
    RAGUpsertResult,
    RAGChunkAndSrc,
)

load_dotenv()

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

        vecs = embed_texts(chunks)

        ids = [
            str(uuid.uuid5(uuid.NAMESPACE_URL, f"{source_id}:{i}"))
            for i in range(len(chunks))
        ]

        payloads = [
            {
                "source": source_id,
                "text": chunks[i],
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

    def _search(question: str, top_k: int = 5):
        try:
            print("SEARCH QUESTION:", question, flush=True)

            query_vec = embed_texts([question])[0]
            print("QUERY VECTOR LENGTH:", len(query_vec), flush=True)

            store = QdrantStorage()
            print("STORE CREATED", flush=True)

            found = store.search(query_vec, top_k)
            print("RAW FOUND:", found, flush=True)

            contexts = [str(c) for c in found.get("contexts", [])]
            sources = [str(s) for s in found.get("sources", [])]

            result = {
                "contexts": contexts,
                "sources": sources,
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

    found = _search(question, top_k)
    print("FOUND DIRECT:", found, flush=True)

    context_block = "\n\n".join(f"- {c}" for c in found["contexts"])

    user_content = (
        "Use the following context to answer the question.\n\n"
        f"Context:\n{context_block}\n\n"
        f"Question: {question}\n"
        "Answer concisely using the context above."
    )

    client = AsyncOpenAI(
        api_key=os.getenv("OPENROUTER_API_KEY"),
        base_url="https://openrouter.ai/api/v1",
    )

    try:
        print("USING MODEL:", "google/gemma-4-26b-a4b-it:free", flush=True)
        print("QUESTION:", question, flush=True)
        print("FOUND:", found, flush=True)

        res = await client.chat.completions.create(
            model="google/gemma-4-26b-a4b-it:free",
            messages=[
                {
                    "role": "system",
                    "content": "You answer questions using only the provided context."
                },
                {
                    "role": "user",
                    "content": user_content
                }
            ],
            max_tokens=512,
            temperature=0.2,
        )

        print("RAW RESPONSE:", res, flush=True)

        answer = res.choices[0].message.content

        return {
            "answer": answer,
            "sources": found["sources"],
            "num_contexts": len(found["contexts"]),
        }

    except RateLimitError:
        return {
        "answer": "The free OpenRouter model is temporarily rate-limited. Please try again in a minute.",
        "sources": found["sources"],
        "num_contexts": len(found["contexts"]),
    }

    except Exception as e:
        return {
        "answer": f"Unexpected error: {str(e)}",
        "sources": found["sources"],
        "num_contexts": len(found["contexts"]),
    }
        


app = FastAPI()

inngest.fast_api.serve(
    app,
    inngest_client,
    functions=[rag_ingest_pdf, rag_query_pdf_ai],
)