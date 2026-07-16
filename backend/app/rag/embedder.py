from sentence_transformers import SentenceTransformer

from app.core.config import settings


class Embedder:
    """Convert text into vector embeddings using Sentence Transformers.

    Uses all-MiniLM-L6-v2 by default — lightweight, fast, and
    produces 384-dimensional vectors. The model is downloaded
    once and cached locally on first use.
    """

    def __init__(self, model_name: str = "all-MiniLM-L6-v2") -> None:
        self._model_name = model_name
        self._model: SentenceTransformer | None = None

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            self._model = SentenceTransformer(self._model_name)
        return self._model

    def embed(self, texts: list[str]) -> list[list[float]]:
        embeddings = self.model.encode(texts, show_progress_bar=False)
        return embeddings.tolist()

    def embed_query(self, text: str) -> list[float]:
        embedding = self.model.encode([text], show_progress_bar=False)
        return embedding[0].tolist()
