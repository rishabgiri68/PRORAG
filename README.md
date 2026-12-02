# ProRAG — Advanced Multi-Modal Research Assistant & RAG Engine

**ProRAG** is a full-stack, production-grade Retrieval-Augmented Generation (RAG) knowledge engine and research assistant. It enables users to upload heterogeneous document formats (PDFs, Markdown, Plain Text, CSV, JSON), perform semantic vector retrieval enhanced by hybrid keyword search, and receive grounded answers with verifiable, clickable citations `[1]`, `[2]`, `[3]` linked directly to exact source passages.

Built as the next-generation DevOps evolution of **ProRAG**, ProRAG v2 eliminates proprietary proxy lock-in, introduces multi-format ingestion, adds complete document lifecycle management, includes Docker/Kubernetes/GitHub Actions CI/CD, and features a modular React 18 + Vite interface.

---

## Architecture

```text
┌────────────────────────────────────────────────────────┐
│               ProRAG Client (React + Vite)           │
│   • Editorial Research UI (Light / Dark Mode)          │
│   • Clickable Citations [1], [2] & Source Drawer       │
│   • Drag & Drop Multi-Format Ingestion                 │
│   • Chunk & Vector Space Inspector                     │
└───────────────────────────┬────────────────────────────┘
                            │ REST / SSE
┌───────────────────────────▼────────────────────────────┐
│                    FastAPI Backend                     │
├────────────────────────────────────────────────────────┤
│ Ingestion:                                             │
│   • Multi-Format Parser (PDF, Markdown, TXT, CSV, JSON)│
│   • Recursive Character Text Splitter with Overlap     │
│                                                        │
│ Vector & Retrieval:                                    │
│   • Fast Semantic Dense Embeddings (Cosine Similarity) │
│   • Sparse BM25 / TF-IDF Keyword Matching              │
│   • Hybrid Retrieval with Reciprocal Rank Scoring      │
│   • Document Deletion & Re-indexing Engine             │
│                                                        │
│ Generation:                                            │
│   • Unified Multi-Provider LLM Engine                  │
│     ├── Built-in Local Synthesizer (Zero-API / Free)   │
│     ├── Google Gemini (2.0 / 1.5 Flash & Pro)          │
│     ├── OpenAI (GPT-4o, GPT-4o-mini)                   │
│     ├── Anthropic Claude / OmniRoute                   │
│     └── Local Ollama (LLaMA 3, Mistral)                │
└────────────────────────────────────────────────────────┘
```

---

## Comparison: ProRAG v1 vs ProRAG v2 (DevOps Edition)

| Feature | ProRAG v1 | ProRAG v2 (DevOps Edition) |
|---|---|---|
| **Document Formats** | PDF only | **PDF, Markdown (.md), Text (.txt), CSV, JSON** |
| **Document Management** | Upload only (no deletion) | **Full CRUD: Upload, Delete, Re-index, Chunk Inspector** |
| **Retrieval Engine** | Standard FAISS (vector only) | **Hybrid Search (Dense Vector + BM25/TF-IDF Keyword)** |
| **LLM Provider** | Hardcoded OmniRoute port 20128 | **Pluggable: Built-in Offline Synthesizer, Gemini, OpenAI, Claude, Ollama** |
| **Zero-Config Fallback** | ❌ Fails if OmniRoute port is down | **✅ Works instantly offline out-of-the-box with built-in extractor** |
| **Frontend Architecture** | Monolithic 1,500-line single file | **Modular Component Architecture (`Header`, `Sidebar`, `ChatArea`, `SourceCard`, `DocManager`, `SettingsModal`)** |
| **Citation System** | Static text citations | **Interactive clickable citation pills with dedicated Evidence Drawer** |
| **Chunk Inspection** | None | **Live Chunk Inspector with keyword filtering and character counters** |
| **Export Capability** | None | **Export complete research transcripts to Markdown** |

---

## Quickstart Guide

### 1. Backend Setup

```powershell
cd backend
python main.py
```

Backend will be live at:
- **API**: `http://127.0.0.1:8000`
- **Swagger Documentation**: `http://127.0.0.1:8000/docs`

### 2. Frontend Setup

In a separate terminal:

```powershell
cd frontend
npm.cmd install
npm.cmd run dev
```

Frontend will be accessible at:
```text
http://127.0.0.1:5173
```

---

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/api/health` | Health check, uptime, active provider, total indexed documents & chunks |
| `GET` | `/api/health/live` | Kubernetes liveness probe |
| `GET` | `/api/health/ready` | Kubernetes readiness probe |
| `GET` | `/metrics` | Prometheus-compatible application & RAG metrics |
| `POST` | `/api/ask` | Query the RAG pipeline with top-k & hybrid retrieval options |
| `POST` | `/api/upload` | Upload & index documents (PDF, TXT, MD, CSV, JSON) |
| `GET` | `/api/documents` | List all documents with size, chunk count, and metadata |
| `DELETE` | `/api/documents/{filename}` | Remove a document from disk and vector index |
| `GET` | `/api/documents/{filename}/chunks` | Retrieve raw segmented chunks for a document |
| `GET` | `/api/settings` | Retrieve active RAG and LLM configuration |
| `POST` | `/api/settings` | Dynamically update active LLM provider, keys, or retrieval parameters |

---

## Configuration & LLM Providers

You can switch between providers at runtime via the **RAG Configuration** modal in the UI or by posting to `/api/settings`:

1. **Local Synthesizer (Default / Offline)**:
   - Zero external dependencies or API keys required.
   - Extracts relevant evidence sentences, synthesizes responses, and attributes citations `[1]`, `[2]`.
2. **Google Gemini**:
   - Provider: `gemini`
   - Model: `gemini-2.0-flash` or `gemini-1.5-flash`
   - Set your Gemini API key in settings or `GEMINI_API_KEY` env variable.
3. **OpenAI**:
   - Provider: `openai`
   - Model: `gpt-4o-mini` or `gpt-4o`
   - Set your OpenAI API key in settings or `OPENAI_API_KEY` env variable.
4. **Custom OpenAI-Compatible / OmniRoute**:
   - Provider: `custom`
   - Base URL: `http://localhost:20128/v1` (or your vLLM / LM Studio port)
   - Model: e.g. `kr/claude-sonnet-4.5`
5. **Ollama**:
   - Provider: `ollama`
   - Base URL: `http://localhost:11434`
   - Model: e.g. `llama3`

---

## Running Automated Tests

```powershell
cd backend
python tests/test_ingestion.py
python tests/test_vectorstore.py
python tests/test_api.py
```

---

## DevOps, Containerization & CI/CD

ProRAG includes a complete DevOps toolkit for automated testing, containerization, observability, and cloud-native deployment:

### 1. Docker & Docker Compose (Production Stack)

```bash
cp .env.example .env
docker compose up -d --build
```
- **Frontend (Nginx + SPA + `/api` reverse proxy)**: `http://localhost:8080`
- **Backend API**: `http://localhost:8000`
- **Prometheus Metrics**: `http://localhost:8000/metrics`

For hot-reload development in containers:
```bash
docker compose -f docker-compose.yml -f docker-compose.dev.yml up --build
```

### 2. GitHub Actions CI/CD Pipelines

- **CI (`.github/workflows/ci.yml`)**: Runs on every push/PR to `main` and `develop`:
  - `backend-ci`: Python 3.11 setup, `ruff` linting, and `pytest` execution.
  - `frontend-ci`: Node.js 20 setup, `npm ci`, and Vite production build validation.
  - `docker-ci`: Multi-stage Docker image builds, Trivy vulnerability scanning, and Compose validation.
- **CD (`.github/workflows/cd.yml`)**: Runs on pushes to `main` or `v*.*.*` tags:
  - Multi-architecture (`linux/amd64`, `linux/arm64`) Docker builds published to GitHub Container Registry (`ghcr.io`) with provenance & SBOM attestations.
- **Dependabot (`.github/dependabot.yml`)**: Weekly automated dependency updates for `pip`, `npm`, `docker`, and `github-actions`.

### 3. Kubernetes Deployment

Manifests are provided under [`k8s/`](./k8s):
- `k8s/namespace.yaml` — Dedicated `prorag` namespace
- `k8s/pvc.yaml` — PersistentVolumeClaim for document & vector store persistence
- `k8s/backend-deployment.yaml` — FastAPI deployment with liveness/readiness probes and Prometheus scrape annotations
- `k8s/frontend-deployment.yaml` — Nginx frontend deployment, ClusterIP Service, and Ingress

Deploy to your cluster:
```bash
# Replace <OWNER> in k8s/*.yaml with your GitHub username/org
kubectl apply -f k8s/
```

