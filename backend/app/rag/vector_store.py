from dataclasses import dataclass

from urllib.parse import urlparse

import chromadb
from chromadb.config import Settings

from app.core.config import settings


@dataclass
class SearchResult:
    """A single retrieval result from the vector store.

    Attributes:
        content: The text content of the retrieved chunk.
        source: The filename this chunk came from.
        score: Similarity score (lower = more similar in ChromaDB).
        metadata: Additional metadata from the stored chunk.
    """

    content: str
    source: str
    score: float
    metadata: dict


class VectorStore:
    """Wrapper around ChromaDB for storing and retrieving document embeddings.

    ChromaDB runs as a separate Docker container (atlas-chromadb).
    We connect via HTTP client to the ChromaDB server.
    """

    COLLECTION_NAME = "atlas_knowledge_base"

    def __init__(self) -> None:
        self._client: chromadb.HttpClient | None = None
        self._collection = None

    @property
    def client(self) -> chromadb.HttpClient:
        if self._client is None:
            parsed = urlparse(settings.chroma_host)
            host = parsed.hostname or "localhost"
            port = parsed.port or 8000
            self._client = chromadb.HttpClient(host=host, port=port)
        return self._client

    @property
    def collection(self):
        if self._collection is None:
            self._collection = self.client.get_or_create_collection(
                name=self.COLLECTION_NAME,
                metadata={"hnsw:space": "cosine"},
            )
        return self._collection

    def add_documents(
        self,
        ids: list[str],
        embeddings: list[list[float]],
        documents: list[str],
        metadatas: list[dict],
    ) -> None:
        self.collection.add(
            ids=ids,
            embeddings=embeddings,
            documents=documents,
            metadatas=metadatas,
        )

    def search(
        self,
        query_embedding: list[float],
        n_results: int = 5,
    ) -> list[SearchResult]:
        results = self.collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
        )

        search_results: list[SearchResult] = []
        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]
        distances = results.get("distances", [[]])[0]

        for doc, meta, dist in zip(documents, metadatas, distances):
            search_results.append(
                SearchResult(
                    content=doc,
                    source=meta.get("source", "unknown"),
                    score=1 - dist,
                    metadata=meta,
                )
            )

        return search_results

    def clear(self) -> None:
        self.client.delete_collection(self.COLLECTION_NAME)
        self._collection = None

    def count(self) -> int:
        return self.collection.count()
