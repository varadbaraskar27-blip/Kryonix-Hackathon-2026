import asyncio
from pathlib import Path
import time

import streamlit as st
import inngest
from dotenv import load_dotenv
import os
import requests

load_dotenv()

st.set_page_config(page_title="IP-SAKTI Sahayak", page_icon="⚖️", layout="centered")


@st.cache_resource
def get_inngest_client() -> inngest.Inngest:
    return inngest.Inngest(app_id="rag_app", is_production=False)


def save_uploaded_pdf(file) -> Path:
    uploads_dir = Path("uploads")
    uploads_dir.mkdir(parents=True, exist_ok=True)
    file_path = uploads_dir / file.name
    file_bytes = file.getbuffer()
    file_path.write_bytes(file_bytes)
    return file_path


async def send_rag_ingest_event(pdf_path: Path) -> None:
    client = get_inngest_client()
    await client.send(
        inngest.Event(
            name="rag/ingest_pdf",
            data={
                "pdf_path": str(pdf_path.resolve()),
                "source_id": pdf_path.name,
            },
        )
    )


st.title("⚖️ IP-SAKTI Sahayak")
st.caption("Evidence-grounded IP guidance for Ayurveda, traditional knowledge, and related Indian IP regimes.")

demo_corpus_dir = Path(__file__).parent / "sample_corpus"
if st.button("Load curated Ayurveda/IP demo sources", use_container_width=True):
    demo_sources = sorted(demo_corpus_dir.glob("*.txt"))
    if not demo_sources:
        st.error("The curated demo corpus is not available.")
    else:
        with st.spinner("Loading curated evidence into the existing retrieval index..."):
            for source in demo_sources:
                asyncio.run(send_rag_ingest_event(source))
        st.success(f"Triggered ingestion for {len(demo_sources)} curated evidence sources.")

with st.expander("Add another evidence document"):
    uploaded = st.file_uploader("Choose a PDF", type=["pdf"], accept_multiple_files=False)

    if uploaded is not None:
        with st.spinner("Uploading and triggering ingestion..."):
            path = save_uploaded_pdf(uploaded)
            asyncio.run(send_rag_ingest_event(path))
            time.sleep(0.3)
        st.success(f"Triggered ingestion for: {path.name}")

st.divider()
st.title("Ask a grounded IP question")


async def send_rag_query_event(question: str, top_k: int, answer_language: str) -> str:
    client = get_inngest_client()

    result = await client.send(
        inngest.Event(
            name="rag/query_pdf_ai",
            data={
                "question": question,
                "top_k": top_k,
                "answer_language": answer_language,
            },
        )
    )

    event_id = result[0]

    print("EVENT ID:", event_id)

    return event_id


def _inngest_api_base() -> str:
    return os.getenv(
        "INNGEST_API_BASE",
        "http://127.0.0.1:8288/v1"
    )


def fetch_runs(event_id: str) -> list[dict]:
    url = f"{_inngest_api_base()}/events/{event_id}/runs"

    print("POLLING:", url)

    response = requests.get(url, timeout=10)

    print("POLL STATUS:", response.status_code)
    print("POLL RESPONSE:", response.text)

    response.raise_for_status()

    data = response.json()

    return data.get("data", [])


def wait_for_run_output(
    event_id: str,
    timeout_s: float = 180.0,
    poll_interval_s: float = 1.0,
) -> dict:

    start = time.time()

    while True:

        runs = fetch_runs(event_id)

        if runs:

            # There can theoretically be multiple runs.
            run = runs[0]

            status = run.get("status")

            print("RUN STATUS:", status)

            if status == "Completed":

                output = run.get("output")

                print("RUN OUTPUT:", output)

                return output or {}

            if status in ("Failed", "Cancelled"):

                print("RUN FAILED:", run)

                raise RuntimeError(
                    f"Inngest function {status}: {run}"
                )

        else:
            print("No runs found yet.")

        if time.time() - start > timeout_s:

            raise TimeoutError(
                f"Timed out waiting for Inngest run. "
                f"Event ID: {event_id}"
            )

        time.sleep(poll_interval_s)


# ============================================================
# QUESTION & ANSWER UI
# ============================================================

st.subheader("💬 Ask IP-SAKTI")

examples = [
    "What IP protection options are relevant for an Ayurvedic formulation?",
    "How is traditional knowledge different from a patent?",
    "How does a geographical indication differ from a trademark for an Ayurveda-related product?",
    "Which source discusses biodiversity-related requirements?",
]
st.caption("Try a supported demo question after loading the curated sources:")
selected_example = st.selectbox("Example questions", ["Select an example…", *examples])

question = st.text_input(
    "Ask a question about the loaded IP-SAKTI evidence:",
    value="" if selected_example == "Select an example…" else selected_example,
    placeholder="e.g. What IP protection options are relevant for an Ayurvedic formulation?"
)

answer_language = st.selectbox("Answer language", ["English", "Hindi", "Marathi"])

top_k = st.slider(
    "Number of relevant chunks to retrieve",
    min_value=1,
    max_value=10,
    value=5
)

if st.button("🔍 Ask", type="primary"):

    if not question.strip():

        st.warning("Please enter a question.")

    else:

        try:

            with st.spinner(
                "Searching your documents and generating an answer..."
            ):

                event_id = asyncio.run(
                    send_rag_query_event(question, top_k, answer_language)
                )

                result = wait_for_run_output(event_id)

            st.success("Answer generated!")

            st.markdown("### 🤖 Answer")

            answer = result.get("answer")

            if answer:
                st.write(answer)
            else:
                st.write(result)

            evidence = result.get("evidence", [])
            st.markdown("### 📚 Sources and evidence")
            if not evidence:
                st.warning("No retrieved evidence was returned. Please load a source and try again.")
            else:
                seen = set()
                for item in evidence:
                    citation = " — ".join(
                        str(part) for part in [
                            item.get("title") or item.get("source"),
                            f"page {item['page']}" if item.get("page") else None,
                            item.get("section"),
                            f"chunk {item['chunk_index']}" if item.get("chunk_index") else None,
                        ] if part
                    )
                    if citation in seen:
                        continue
                    seen.add(citation)
                    with st.expander(citation):
                        st.caption(f"Retrieved similarity: {item.get('score', 0):.2f}" if item.get("score") is not None else "Retrieved evidence")
                        st.write(item.get("text", ""))

        except Exception as e:

            st.error(f"Something went wrong: {e}")

st.divider()
st.caption("For informational guidance; not a substitute for advice from a qualified IP/legal professional.")
