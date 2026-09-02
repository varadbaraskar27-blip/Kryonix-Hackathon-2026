from qdrant_client import QdrantClient
from qdrant_client.models import VectorParams, Distance, PointStruct
from qdrant_client.models import (
    Filter,
    FieldCondition,
    MatchValue,
)

class QdrantStorage:
    def __init__(
        self,
        url: str = "http://localhost:6333",
        collection: str = "docs",
        dim: int = 1024,  # Change this to match your embedding model
    ):
        self.client = QdrantClient(url=url, timeout=30)
        self.collection = collection

        if not self.client.collection_exists(collection_name=self.collection):
            self.client.create_collection(
                collection_name=self.collection,
                vectors_config=VectorParams(
                    size=1024,
                    distance=Distance.COSINE,
                ),
            )

    def upsert(self, ids, vectors, payloads):
        points = [
            PointStruct(
                id=ids[i],
                vector=vectors[i],
                payload=payloads[i],
            )
            for i in range(len(ids))
        ]

        self.client.upsert(
            collection_name=self.collection,
            points=points,
        )

    def search(
        self,
        query_vector,
        top_k: int = 5,
        source_id: str | None = None,
        min_score: float = 0.45,
    ):
        query_filter = None

        if source_id:
            query_filter = Filter(
                must=[
                    FieldCondition(
                        key="source",
                        match=MatchValue(value=source_id),
                    )
                ]
            )

        results = self.client.query_points(
            collection_name=self.collection,
            query=query_vector,
            limit=top_k,
            query_filter=query_filter,
            with_payload=True,
        ).points

        contexts = []
        sources = set()
        evidence = []

        for result in results:
            # Do not pass weak semantic matches to generation as evidence.
            if result.score is None or result.score < min_score:
                continue

            payload = result.payload or {}

            text = payload.get("text", "")
            source = payload.get("source", "")

            if text:
                contexts.append(str(text))

                # Keep this tied to the returned vector result: the UI can
                # display only metadata actually stored at ingestion time.
                evidence.append({
                    "title": str(payload.get("title") or source or "Untitled source"),
                    "source": str(source),
                    "page": payload.get("page"),
                    "section": payload.get("section"),
                    "chunk_index": payload.get("chunk_index"),
                    "text": str(text),
                    "score": float(result.score) if result.score is not None else None,
                })

            if source:
                sources.add(str(source))

        return {
            "contexts": contexts,
            "sources": list(sources),
            "evidence": evidence,
        }
