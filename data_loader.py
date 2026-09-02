from sentence_transformers import SentenceTransformer
from llama_index.readers.file import PDFReader
from llama_index.core.node_parser import SentenceSplitter
from dotenv import load_dotenv
from pathlib import Path

load_dotenv()

embed_model = SentenceTransformer("BAAI/bge-m3")

EMBED_DIM = 1024

splitter = SentenceSplitter(chunk_size=1000, chunk_overlap=200)

def _chunks_with_metadata(text: str, metadata: dict, start_index: int) -> list[dict]:
    """Split one source passage while keeping its evidence metadata attached."""
    return [
        {
            "text": chunk,
            **metadata,
            "chunk_index": start_index + offset + 1,
        }
        for offset, chunk in enumerate(splitter.split_text(text))
        if chunk.strip()
    ]


def load_and_chunk_pdf(path: str) -> list[dict]:
    """Load a PDF (or curated text brief) into text chunks with source metadata."""
    source_path = Path(path)
    source_name = source_path.name
    title = source_path.stem.replace("_", " ")
    chunks: list[dict] = []

    # Text briefs are deliberately supported for the small curated demo corpus.
    # Uploaded PDFs continue to use the existing PDFReader path.
    if source_path.suffix.lower() == ".txt":
        raw_text = source_path.read_text(encoding="utf-8")
        lines = raw_text.splitlines()
        if lines and lines[0].startswith("# "):
            title = lines[0][2:].strip()

        section = None
        buffer: list[str] = []
        chunk_index = 0
        for line in lines[1:]:
            if line.startswith("## "):
                if buffer:
                    created = _chunks_with_metadata(
                        "\n".join(buffer).strip(),
                        {"title": title, "source": source_name, "section": section},
                        chunk_index,
                    )
                    chunks.extend(created)
                    chunk_index += len(created)
                    buffer = []
                section = line[3:].strip()
            else:
                buffer.append(line)
        if buffer:
            chunks.extend(_chunks_with_metadata(
                "\n".join(buffer).strip(),
                {"title": title, "source": source_name, "section": section},
                chunk_index,
            ))
        return chunks

    docs = PDFReader().load_data(file=path)
    for page_number, document in enumerate(docs, start=1):
        text = getattr(document, "text", None)
        if not text:
            continue
        document_metadata = getattr(document, "metadata", {}) or {}
        page = document_metadata.get("page_label") or document_metadata.get("page") or page_number
        created = _chunks_with_metadata(
            text,
            {"title": document_metadata.get("title") or title, "source": source_name, "page": page},
            len(chunks),
        )
        chunks.extend(created)
    return chunks


def embed_texts(texts: list[str]) -> list[list[float]]:
    embeddings = embed_model.encode(
        texts,
        normalize_embeddings=True,
        convert_to_numpy=True
    )

    return embeddings.tolist()
