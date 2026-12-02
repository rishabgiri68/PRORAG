import json
import os
from pathlib import Path
from typing import List, Tuple, Dict, Any, Optional
import numpy as np

from app.ingestion.parser import DocumentChunk
from app.embeddings.embedder import BaseEmbedder, get_embedder, FastSemanticEmbedder

class HybridVectorStore:
    def __init__(self, embedder: Optional[BaseEmbedder] = None):
        self.embedder = embedder or get_embedder()
        self.documents: List[DocumentChunk] = []
        self.embeddings: Optional[np.ndarray] = None

    def add_documents(self, documents: List[DocumentChunk]):
        if not documents:
            return

        texts = [doc.page_content for doc in documents]

        # Update embedder corpus if FastSemanticEmbedder
        if isinstance(self.embedder, FastSemanticEmbedder):
            all_texts = [d.page_content for d in self.documents] + texts
            self.embedder.fit_corpus(all_texts)
            # Recompute existing embeddings with updated vocabulary
            if all_texts:
                self.embeddings = self.embedder.embed_documents(all_texts)
                self.documents.extend(documents)
                return

        new_embeddings = self.embedder.embed_documents(texts)
        if self.embeddings is None or len(self.embeddings) == 0:
            self.embeddings = new_embeddings
        else:
            self.embeddings = np.vstack([self.embeddings, new_embeddings])

        self.documents.extend(documents)

    def delete_document(self, filename: str) -> int:
        """Remove all chunks associated with a specific file."""
        if not self.documents:
            return 0

        keep_indices = [
            i for i, doc in enumerate(self.documents)
            if doc.metadata.get("source") != filename
        ]

        removed_count = len(self.documents) - len(keep_indices)
        if removed_count == 0:
            return 0

        self.documents = [self.documents[i] for i in keep_indices]
        if self.embeddings is not None and len(keep_indices) > 0:
            if isinstance(self.embedder, FastSemanticEmbedder):
                all_texts = [d.page_content for d in self.documents]
                if all_texts:
                    self.embedder.fit_corpus(all_texts)
                    self.embeddings = self.embedder.embed_documents(all_texts)
                else:
                    self.embeddings = None
            else:
                self.embeddings = self.embeddings[keep_indices]
        else:
            self.embeddings = None

        return removed_count

    def similarity_search_with_score(self, query: str, k: int = 3) -> List[Tuple[DocumentChunk, float]]:
        if not self.documents or self.embeddings is None or len(self.embeddings) == 0:
            return []

        query_vec = self.embedder.embed_query(query)
        # Cosine similarity (vectors are L2 normalized)
        scores = np.dot(self.embeddings, query_vec)
        # Convert NaN or -inf to 0
        scores = np.nan_to_num(scores, nan=0.0)

        # Top-K indices
        top_k = min(k, len(self.documents))
        top_indices = np.argsort(scores)[::-1][:top_k]

        results = []
        for idx in top_indices:
            results.append((self.documents[idx], float(scores[idx])))

        return results

    def hybrid_search(self, query: str, k: int = 3, semantic_weight: float = 0.7) -> List[Tuple[DocumentChunk, float]]:
        """Combine dense semantic similarity with keyword exact match boost."""
        if not self.documents or self.embeddings is None or len(self.embeddings) == 0:
            return []

        # 1. Direct dense cosine similarity per document
        query_vec = self.embedder.embed_query(query)
        dense_scores = np.dot(self.embeddings, query_vec)
        dense_scores = np.nan_to_num(dense_scores, nan=0.0)

        # 2. Keyword exact matching
        keywords = [kw.lower() for kw in query.split() if len(kw) > 2]
        final_scores = []

        for idx, doc in enumerate(self.documents):
            content_lower = doc.page_content.lower()
            if keywords:
                keyword_hits = sum(1 for kw in keywords if kw in content_lower)
                keyword_score = keyword_hits / len(keywords)
            else:
                keyword_score = 0.0

            dense_score = float(dense_scores[idx])
            combined_score = (semantic_weight * dense_score) + ((1.0 - semantic_weight) * keyword_score)
            final_scores.append((doc, combined_score))

        # Sort by combined score descending
        final_scores.sort(key=lambda x: x[1], reverse=True)
        return final_scores[:min(k, len(final_scores))]

    def get_document_summary(self) -> List[Dict[str, Any]]:
        """Return summary of all indexed documents."""
        doc_map = {}
        for doc in self.documents:
            src = doc.metadata.get("source", "unknown")
            if src not in doc_map:
                doc_map[src] = {
                    "source": src,
                    "chunks": 0,
                    "type": doc.metadata.get("type", "unknown"),
                    "total_chars": 0
                }
            doc_map[src]["chunks"] += 1
            doc_map[src]["total_chars"] += len(doc.page_content)

        return list(doc_map.values())

    def get_chunks_for_file(self, filename: str) -> List[Dict[str, Any]]:
        return [
            {
                "page_content": d.page_content,
                "metadata": d.metadata
            }
            for d in self.documents if d.metadata.get("source") == filename
        ]

    def save(self, directory: str):
        path = Path(directory)
        path.mkdir(parents=True, exist_ok=True)

        meta_file = path / "documents.json"
        emb_file = path / "embeddings.npy"

        # Serialize documents
        data = [doc.to_dict() for doc in self.documents]
        with open(meta_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

        # Save embeddings
        if self.embeddings is not None and len(self.embeddings) > 0:
            np.save(str(emb_file), self.embeddings)
        elif emb_file.exists():
            emb_file.unlink()

    def load(self, directory: str):
        path = Path(directory)
        meta_file = path / "documents.json"
        emb_file = path / "embeddings.npy"

        if not meta_file.exists():
            self.documents = []
            self.embeddings = None
            return

        with open(meta_file, "r", encoding="utf-8") as f:
            data = json.load(f)

        self.documents = [
            DocumentChunk(
                page_content=item["page_content"],
                metadata=item.get("metadata", {})
            )
            for item in data
        ]

        if emb_file.exists():
            self.embeddings = np.load(str(emb_file))
            if isinstance(self.embedder, FastSemanticEmbedder):
                all_texts = [d.page_content for d in self.documents]
                self.embedder.fit_corpus(all_texts)
        else:
            if self.documents:
                texts = [d.page_content for d in self.documents]
                self.embeddings = self.embedder.embed_documents(texts)
            else:
                self.embeddings = None
