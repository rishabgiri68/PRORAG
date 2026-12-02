import logging
import shutil
import time
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, UploadFile, File, HTTPException, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel

from app.config import DOCUMENTS_DIR, VECTORSTORE_DIR, active_settings
from app.ingestion.parser import parse_document
from app.ingestion.chunker import split_documents
from app.vectorstore.vector_store import HybridVectorStore
from app.retrieval.retriever import Retriever
from app.generation.llm import UnifiedLLM
from app.rag.pipeline import RAGPipeline

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
)
logger = logging.getLogger("prorag.api")

START_TIME = time.time()
METRICS = {
    "http_requests_total": 0,
    "ask_queries_total": 0,
    "uploads_total": 0,
    "deletes_total": 0,
    "errors_total": 0,
    "last_query_latency_seconds": 0.0,
}

app = FastAPI(
    title="ProRAG API",
    description="Next-Generation Multi-Modal RAG Knowledge Assistant & Research Engine",
    version="2.0.0",
)

# Enable CORS for frontend dev servers
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def track_requests(request: Request, call_next):
    METRICS["http_requests_total"] += 1
    start = time.perf_counter()
    try:
        response: Response = await call_next(request)
        duration = time.perf_counter() - start
        if response.status_code >= 500:
            METRICS["errors_total"] += 1
        logger.info("%s %s -> %d (%.3fs)", request.method, request.url.path, response.status_code, duration)
        return response
    except Exception:
        METRICS["errors_total"] += 1
        raise


# Initialize vector store & load existing data
vector_store = HybridVectorStore()
vector_store.load(str(VECTORSTORE_DIR))

if not vector_store.documents:
    for doc_file in sorted(DOCUMENTS_DIR.glob("*")):
        if doc_file.is_file() and not doc_file.name.startswith("."):
            try:
                raw = parse_document(str(doc_file))
                if raw:
                    chunks = split_documents(
                        raw,
                        chunk_size=active_settings.chunk_size,
                        chunk_overlap=active_settings.chunk_overlap,
                    )
                    vector_store.add_documents(chunks)
            except Exception as exc:
                logger.warning("Failed to bootstrap document %s: %s", doc_file.name, exc)
    if vector_store.documents:
        vector_store.save(str(VECTORSTORE_DIR))
        logger.info("Bootstrapped %d chunks from %s", len(vector_store.documents), DOCUMENTS_DIR)

# Initialize LLM & RAG pipeline
llm = UnifiedLLM(
    provider=active_settings.llm_provider,
    api_key=active_settings.api_key,
    model_name=active_settings.model_name,
    custom_base_url=active_settings.custom_base_url,
)
retriever = Retriever(vector_store)
rag_pipeline = RAGPipeline(retriever=retriever, llm=llm)


# -------------------------------------------------------------
# Schemas
# -------------------------------------------------------------
class AskRequest(BaseModel):
    query: str
    k: Optional[int] = None
    hybrid: Optional[bool] = None


class SettingsUpdateRequest(BaseModel):
    chunk_size: Optional[int] = None
    chunk_overlap: Optional[int] = None
    top_k: Optional[int] = None
    hybrid_search: Optional[bool] = None
    llm_provider: Optional[str] = None
    model_name: Optional[str] = None
    api_key: Optional[str] = None
    custom_base_url: Optional[str] = None
    temperature: Optional[float] = None


# -------------------------------------------------------------
# Health, Probes & Observability Endpoints
# -------------------------------------------------------------
@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "service": "ProRAG API",
        "version": "2.0.0",
        "uptime_seconds": round(time.time() - START_TIME, 2),
        "total_documents": len(vector_store.get_document_summary()),
        "total_chunks": len(vector_store.documents),
        "active_provider": active_settings.llm_provider,
    }


@app.get("/api/health/live")
def liveness_probe():
    return {"status": "alive"}


@app.get("/api/health/ready")
def readiness_probe():
    return {
        "status": "ready",
        "vectorstore_loaded": True,
        "indexed_chunks": len(vector_store.documents),
    }


@app.get("/metrics", response_class=PlainTextResponse)
def prometheus_metrics():
    uptime = time.time() - START_TIME
    doc_count = len(vector_store.get_document_summary())
    chunk_count = len(vector_store.documents)
    lines = [
        "# HELP prorag_uptime_seconds Application uptime in seconds",
        "# TYPE prorag_uptime_seconds gauge",
        f"prorag_uptime_seconds {uptime:.2f}",
        "# HELP prorag_indexed_documents Number of indexed documents",
        "# TYPE prorag_indexed_documents gauge",
        f"prorag_indexed_documents {doc_count}",
        "# HELP prorag_indexed_chunks Number of indexed text chunks",
        "# TYPE prorag_indexed_chunks gauge",
        f"prorag_indexed_chunks {chunk_count}",
        "# HELP prorag_http_requests_total Total HTTP requests processed",
        "# TYPE prorag_http_requests_total counter",
        f"prorag_http_requests_total {METRICS['http_requests_total']}",
        "# HELP prorag_ask_queries_total Total RAG queries served",
        "# TYPE prorag_ask_queries_total counter",
        f"prorag_ask_queries_total {METRICS['ask_queries_total']}",
        "# HELP prorag_uploads_total Total document uploads",
        "# TYPE prorag_uploads_total counter",
        f"prorag_uploads_total {METRICS['uploads_total']}",
        "# HELP prorag_errors_total Total server errors",
        "# TYPE prorag_errors_total counter",
        f"prorag_errors_total {METRICS['errors_total']}",
        "# HELP prorag_last_query_latency_seconds Latency of the most recent RAG query",
        "# TYPE prorag_last_query_latency_seconds gauge",
        f"prorag_last_query_latency_seconds {METRICS['last_query_latency_seconds']:.4f}",
    ]
    return "\n".join(lines) + "\n"


@app.get("/api/settings")
def get_settings():
    data = active_settings.model_dump() if hasattr(active_settings, "model_dump") else active_settings.dict()
    if data.get("api_key"):
        data["api_key"] = "***configured***"
    return data


@app.post("/api/settings")
def update_settings(req: SettingsUpdateRequest):
    global llm, rag_pipeline

    if req.chunk_size is not None:
        active_settings.chunk_size = req.chunk_size
    if req.chunk_overlap is not None:
        active_settings.chunk_overlap = req.chunk_overlap
    if req.top_k is not None:
        active_settings.top_k = req.top_k
    if req.hybrid_search is not None:
        active_settings.hybrid_search = req.hybrid_search
    if req.llm_provider is not None:
        active_settings.llm_provider = req.llm_provider
    if req.model_name is not None:
        active_settings.model_name = req.model_name
    if req.api_key is not None and req.api_key != "***configured***":
        active_settings.api_key = req.api_key
    if req.custom_base_url is not None:
        active_settings.custom_base_url = req.custom_base_url
    if req.temperature is not None:
        active_settings.temperature = req.temperature

    # Update LLM instance
    llm = UnifiedLLM(
        provider=active_settings.llm_provider,
        api_key=active_settings.api_key,
        model_name=active_settings.model_name,
        custom_base_url=active_settings.custom_base_url,
    )
    rag_pipeline = RAGPipeline(retriever=retriever, llm=llm)

    data = active_settings.model_dump() if hasattr(active_settings, "model_dump") else active_settings.dict()
    if data.get("api_key"):
        data["api_key"] = "***configured***"
    return {"message": "Settings updated successfully", "settings": data}


@app.post("/api/ask")
def ask_question(request: AskRequest):
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")

    METRICS["ask_queries_total"] += 1
    start = time.perf_counter()
    k = request.k or active_settings.top_k
    hybrid = request.hybrid if request.hybrid is not None else active_settings.hybrid_search

    result = rag_pipeline.ask(query=request.query, k=k, hybrid=hybrid)
    METRICS["last_query_latency_seconds"] = time.perf_counter() - start
    return result


@app.post("/api/upload")
async def upload_documents(file: UploadFile = File(...)):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file selected.")

    safe_filename = Path(file.filename).name
    destination = DOCUMENTS_DIR / safe_filename

    try:
        with open(destination, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to save file: {str(e)}")

    try:
        # Parse document
        raw_chunks = parse_document(str(destination))
        if not raw_chunks:
            raise HTTPException(status_code=400, detail="Could not extract text from document.")

        # Chunk document
        chunks = split_documents(
            raw_chunks,
            chunk_size=active_settings.chunk_size,
            chunk_overlap=active_settings.chunk_overlap,
        )

        # Remove previous version if re-uploading
        vector_store.delete_document(safe_filename)

        # Index chunks
        vector_store.add_documents(chunks)
        vector_store.save(str(VECTORSTORE_DIR))
        METRICS["uploads_total"] += 1

        return {
            "message": "Document uploaded and indexed successfully",
            "filename": safe_filename,
            "type": destination.suffix.lstrip("."),
            "pages": len(raw_chunks),
            "chunks": len(chunks),
            "size": destination.stat().st_size,
        }

    except Exception as e:
        if destination.exists():
            destination.unlink(missing_ok=True)
        raise HTTPException(status_code=500, detail=f"Indexing failed: {str(e)}")


@app.get("/api/documents")
def list_documents():
    docs_summary = {item["source"]: item for item in vector_store.get_document_summary()}
    documents = []

    for path in sorted(DOCUMENTS_DIR.glob("*")):
        if path.is_file() and not path.name.startswith("."):
            summary = docs_summary.get(path.name, {})
            documents.append({
                "name": path.name,
                "type": path.suffix.lstrip(".").upper() or "FILE",
                "size": path.stat().st_size,
                "chunks": summary.get("chunks", 0),
                "total_chars": summary.get("total_chars", 0),
                "updated_at": path.stat().st_mtime,
            })

    return {
        "count": len(documents),
        "total_chunks": len(vector_store.documents),
        "documents": documents,
    }


@app.delete("/api/documents/{filename}")
def delete_document(filename: str):
    file_path = DOCUMENTS_DIR / filename
    removed_chunks = vector_store.delete_document(filename)
    vector_store.save(str(VECTORSTORE_DIR))
    METRICS["deletes_total"] += 1

    if file_path.exists():
        file_path.unlink()

    return {
        "message": f"Document '{filename}' deleted successfully.",
        "removed_chunks": removed_chunks,
    }


@app.get("/api/documents/{filename}/chunks")
def get_document_chunks(filename: str):
    chunks = vector_store.get_chunks_for_file(filename)
    return {
        "filename": filename,
        "count": len(chunks),
        "chunks": chunks,
    }
