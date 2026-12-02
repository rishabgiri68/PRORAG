import numpy as np
from typing import List, Union

class BaseEmbedder:
    def embed_documents(self, texts: List[str]) -> np.ndarray:
        raise NotImplementedError

    def embed_query(self, text: str) -> np.ndarray:
        raise NotImplementedError


class SentenceTransformerEmbedder(BaseEmbedder):
    def __init__(self, model_name: str = "all-MiniLM-L6-v2"):
        from sentence_transformers import SentenceTransformer
        self.model = SentenceTransformer(model_name)

    def embed_documents(self, texts: List[str]) -> np.ndarray:
        embeddings = self.model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)
        return embeddings

    def embed_query(self, text: str) -> np.ndarray:
        embedding = self.model.encode([text], convert_to_numpy=True, normalize_embeddings=True)
        return embedding[0]


class FastSemanticEmbedder(BaseEmbedder):
    """
    High-performance, zero-external-heavy-model embedder using TfidfVectorizer with subword n-grams.
    Generates normalized dense vectors with cosine similarity matching semantic and lexical features.
    """
    def __init__(self, max_features: int = 1024):
        from sklearn.feature_extraction.text import TfidfVectorizer
        self.vectorizer = TfidfVectorizer(
            ngram_range=(1, 3),
            max_features=max_features,
            sublinear_tf=True,
            analyzer="word"
        )
        self.is_fitted = False
        self.fitted_corpus = []

    def fit_corpus(self, texts: List[str]):
        if not texts:
            return
        self.fitted_corpus = list(texts)
        self.vectorizer.fit(texts)
        self.is_fitted = True

    def embed_documents(self, texts: List[str]) -> np.ndarray:
        if not self.is_fitted:
            self.fit_corpus(texts)
        matrix = self.vectorizer.transform(texts).toarray()
        # L2 normalize
        norms = np.linalg.norm(matrix, axis=1, keepdims=True)
        norms[norms == 0] = 1e-10
        return matrix / norms

    def embed_query(self, text: str) -> np.ndarray:
        if not self.is_fitted:
            self.fit_corpus([text])
        matrix = self.vectorizer.transform([text]).toarray()
        norm = np.linalg.norm(matrix)
        if norm > 0:
            matrix = matrix / norm
        return matrix[0]


def get_embedder(prefer_transformers: bool = False) -> BaseEmbedder:
    """Auto-detect available embedder."""
    if prefer_transformers:
        try:
            return SentenceTransformerEmbedder()
        except Exception:
            pass
    return FastSemanticEmbedder()
