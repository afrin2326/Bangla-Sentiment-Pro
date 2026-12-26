
from sentence_transformers import SentenceTransformer
from typing import List


class EmbeddingModel:

    def __init__(
        self,
        model_name: str = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
    ):
        """
        Initialize the multilingual embedding model.
        """

        self.model = SentenceTransformer(
            model_name,
            device="cpu"
        )

    def generate_embeddings(self, texts: List[str]) -> List[List[float]]:
        """
        Convert a list of texts into numerical vectors.
        """

        if not texts:
            return []

        embeddings = self.model.encode(
            texts,
            convert_to_numpy=True,
            normalize_embeddings=True,
            show_progress_bar=False
        )

        return embeddings.tolist()
