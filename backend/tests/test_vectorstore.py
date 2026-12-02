import sys
from pathlib import Path
from tempfile import TemporaryDirectory
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.ingestion.parser import DocumentChunk
from app.vectorstore.vector_store import HybridVectorStore
from app.retrieval.retriever import Retriever
from app.generation.llm import UnifiedLLM
from app.rag.pipeline import RAGPipeline

def test_vectorstore_and_rag():
    with TemporaryDirectory() as tmp_dir:
        store = HybridVectorStore()
        chunks = [
            DocumentChunk("Retrieval augmented generation connects parametric and non-parametric memory.", {"source": "rag_intro.pdf", "page": 1}),
            DocumentChunk("FAISS allows high-speed nearest neighbor search for vector embeddings.", {"source": "faiss.pdf", "page": 1}),
            DocumentChunk("Photosynthesis converts sunlight into chemical energy.", {"source": "bio.pdf", "page": 1}),
        ]
        store.add_documents(chunks)
        store.save(tmp_dir)

        # Reload store
        store_loaded = HybridVectorStore()
        store_loaded.load(tmp_dir)
        assert len(store_loaded.documents) == 3

        # Test retriever
        retriever = Retriever(store_loaded)
        results = retriever.retrieve("What is RAG and memory?", k=2)
        assert len(results) == 2
        assert "rag_intro.pdf" in results[0]["source"] or "faiss.pdf" in results[0]["source"]

        # Test RAG Pipeline
        llm = UnifiedLLM(provider="local")
        pipeline = RAGPipeline(retriever=retriever, llm=llm)
        resp = pipeline.ask("How does RAG connect memory?", k=2)
        assert "answer" in resp
        assert len(resp["sources"]) == 2
        assert len(resp["cited_sources"]) > 0

        # Test deletion
        removed = store_loaded.delete_document("bio.pdf")
        assert removed == 1
        assert len(store_loaded.documents) == 2

    print("VectorStore and RAG Pipeline tests passed!")

if __name__ == "__main__":
    test_vectorstore_and_rag()
