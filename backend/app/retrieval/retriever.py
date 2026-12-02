import numpy as np
from typing import List, Dict, Any
from app.vectorstore.vector_store import HybridVectorStore

class Retriever:
    def __init__(self, vector_store: HybridVectorStore):
        self.vector_store = vector_store

    def retrieve(self, query: str, k: int = 3, hybrid: bool = True) -> List[Dict[str, Any]]:
        """Retrieve top-k relevant chunks with metadata and calibrated confidence."""
        if hybrid:
            results = self.vector_store.hybrid_search(query, k=k)
        else:
            results = self.vector_store.similarity_search_with_score(query, k=k)

        formatted = []
        for rank, (doc, score) in enumerate(results, start=1):
            normalized_score = max(0.0, float(score))

            # Calibrate raw score into an intuitive 0-100% relevance confidence
            if normalized_score > 0.01:
                calibrated = 1.0 / (1.0 + np.exp(-12.0 * (normalized_score - 0.10)))
                pct_value = round(float(calibrated) * 100, 1)
                pct_value = min(98.5, max(15.0, pct_value))
            else:
                pct_value = 5.0

            formatted.append({
                "rank": rank,
                "content": doc.page_content,
                "score": round(normalized_score, 4),
                "similarity_pct": f"{pct_value}%",
                "source": doc.metadata.get("source", "Unknown"),
                "page": doc.metadata.get("page", 1),
                "chunk_index": doc.metadata.get("chunk_index", rank),
                "type": doc.metadata.get("type", "text"),
                "metadata": doc.metadata,
            })

        return formatted
