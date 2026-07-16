from pathlib import Path
from uuid import uuid4

from app.rag.chunker import Chunk
from app.rag.chunker import MarkdownChunker
from app.rag.document_loader import DocumentLoader
from app.rag.embedder import Embedder
from app.rag.vector_store import SearchResult, VectorStore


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

    def ingest_directory(self, directory: str | Path) -> int:
        """Ingest all Markdown files from a directory.

        Returns the number of chunks stored.
        """
        documents = DocumentLoader.load_directory(directory)

        all_chunks: list[Chunk] = []
        for filename, content in documents:
            chunks = self.chunker.chunk(content, source=filename)
            all_chunks.extend(chunks)

        if not all_chunks:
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

        return len(all_chunks)

    def retrieve(
        self, query: str, n_results: int = 5
    ) -> list[SearchResult]:
        """Retrieve relevant chunks for a given query.

        Returns a list of SearchResult sorted by relevance.
        """
        query_embedding = self.embedder.embed_query(query)
        return self.vector_store.search(
            query_embedding, n_results=n_results
        )

    def get_context(self, query: str, n_results: int = 5) -> str:
        """Retrieve and format context as a single string.

        This is the text that gets injected into the LLM prompt
        alongside the user's question.
        """
        results = self.retrieve(query, n_results=n_results)
        if not results:
            return ""

        context_parts = []
        for i, result in enumerate(results, 1):
            context_parts.append(
                f"[Source: {result.source}]\n{result.content}"
            )

        return "\n\n---\n\n".join(context_parts)
