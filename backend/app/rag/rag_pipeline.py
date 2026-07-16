import logging
from pathlib import Path
from uuid import uuid4

from app.rag.chunker import Chunk
from app.rag.chunker import MarkdownChunker
from app.rag.document_loader import DocumentLoader
from app.rag.embedder import Embedder
from app.rag.vector_store import SearchResult, VectorStore
from app.services.intent_service import expand_query

logger = logging.getLogger(__name__)


class RAGPipeline:
    """Orchestrates the full RAG pipeline.

    Ingest flow:
        load markdown → chunk → embed → store in ChromaDB

    Retrieve flow:
        query text → embed → search ChromaDB → return relevant chunks
    """

    def __init__(
        self,
        chunker: MarkdownChunker | None = None,
        embedder: Embedder | None = None,
        vector_store: VectorStore | None = None,
    ) -> None:
        self.chunker = chunker or MarkdownChunker()
        self.embedder = embedder or Embedder()
        self.vector_store = vector_store or VectorStore()

    def ingest_directory(self, directory: str | Path, refresh: bool = False) -> int:
        """Ingest all Markdown files from a directory.

        Returns the number of chunks stored.
        """
        dir_path = Path(directory)
        documents = DocumentLoader.load_directory(directory)

        if refresh and self.vector_store.count() > 0:
            logger.info("Clearing existing knowledge base before re-ingest")
            self.vector_store.clear()

        logger.info("Loading %d markdown files from %s", len(documents), dir_path)
        for filename, _ in documents:
            logger.info("  → %s", filename)

        all_chunks: list[Chunk] = []
        for filename, content in documents:
            chunks = self.chunker.chunk(content, source=filename)
            logger.info("  %s: %d chunks", filename, len(chunks))
            all_chunks.extend(chunks)

        if not all_chunks:
            logger.warning("No chunks generated from knowledge base")
            return 0

        texts = [c.content for c in all_chunks]
        embeddings = self.embedder.embed(texts)

        ids = [str(uuid4()) for _ in all_chunks]
        metadatas = [
            {"source": c.source, **c.metadata} for c in all_chunks
        ]

        self.vector_store.add_documents(
            ids=ids,
            embeddings=embeddings,
            documents=texts,
            metadatas=metadatas,
        )

        logger.info("Stored %d chunks in ChromaDB", len(all_chunks))
        return len(all_chunks)

    def retrieve(
        self, query: str, n_results: int = 5
    ) -> list[SearchResult]:
        """Retrieve relevant chunks for a given query."""
        query_embedding = self.embedder.embed_query(query)
        return self.vector_store.search(
            query_embedding, n_results=n_results
        )

    def retrieve_multi(self, query: str, n_results: int = 5) -> list[SearchResult]:
        """Retrieve using original + expanded queries, deduplicated by content."""
        seen: set[str] = set()
        merged: list[SearchResult] = []

        for q in expand_query(query):
            for result in self.retrieve(q, n_results=n_results):
                key = result.content[:120]
                if key not in seen:
                    seen.add(key)
                    merged.append(result)

        merged.sort(key=lambda r: r.score, reverse=True)
        return merged[:n_results]

    def get_context_with_confidence(
        self, query: str, n_results: int = 5, min_score: float = 0.35
    ) -> tuple[str, float]:
        """Retrieve context and return max confidence score."""
        results = self.retrieve_multi(query, n_results=n_results)
        if not results:
            return "", 0.0

        max_score = max(r.score for r in results)
        if max_score < min_score:
            logger.info(
                "RAG confidence too low (%.2f < %.2f) for: %s",
                max_score,
                min_score,
                query[:50],
            )
            return "", max_score

        context_parts = []
        for result in results:
            context_parts.append(
                f"[Source: {result.source}]\n{result.content}"
            )

        return "\n\n---\n\n".join(context_parts), max_score

    def get_context(self, query: str, n_results: int = 5) -> str:
        """Retrieve and format context as a single string."""
        results = self.retrieve_multi(query, n_results=n_results)
        if not results:
            logger.info("RAG: no results for query: %s", query[:80])
            return ""

        logger.info(
            "RAG: %d results for '%s' — sources: %s",
            len(results),
            query[:50],
            ", ".join({r.source for r in results}),
        )

        context_parts = []
        for result in results:
            context_parts.append(
                f"[Source: {result.source}]\n{result.content}"
            )

        return "\n\n---\n\n".join(context_parts)
