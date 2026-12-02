# Deep Dive: Modern Retrieval-Augmented Generation (RAG) Architecture

## 1. Introduction & The Parametric Memory Dilemma
Large Language Models (LLMs) encode vast amounts of factual knowledge within their parameters. However, parametric memory suffers from three fundamental issues:
1. Hallucination: The model generates plausible yet factually incorrect assertions when uncertain.
2. Temporal Staleness: Knowledge is strictly frozen at the training cutoff date.
3. Lack of Provenance: The model cannot produce verifiable citations or audit trails for its assertions.

Retrieval-Augmented Generation (RAG) resolves these limitations by separating memory into two distinct tiers: parametric memory (the LLM's language fluency and reasoning ability) and non-parametric memory (external searchable knowledge bases and vector stores).

## 2. Document Ingestion & Chunking Strategies
Effective RAG begins with high-quality document ingestion. Raw documents must be partitioned into semantic chunks:
- Fixed-Size Chunking: Arbitrary word or character count splitting (e.g. 500 characters). Simple but often severs sentences mid-thought.
- Recursive Character Text Splitting: Splits text hierarchically using paragraphs (`\n\n`), newlines (`\n`), and punctuation boundaries before falling back to words.
- Chunk Overlap: Retaining an overlap (typically 10% to 20%, e.g., 100-200 characters) between consecutive chunks preserves semantic continuity across boundaries.

## 3. Dense Vector Embeddings & Similarity Search
Chunks are mapped into high-dimensional vector representations using embedding models such as `all-MiniLM-L6-v2` or `text-embedding-3-small`.
- High dimensional embeddings place semantically similar phrases near each other in vector space, measured via Cosine Similarity or Dot Product.
- Vector indexing structures such as FAISS (Facebook AI Similarity Search), HNSW (Hierarchical Navigable Small World), and inverted indexes allow sub-millisecond nearest neighbor search over millions of documents.

## 4. Hybrid Search & Reciprocal Rank Fusion
While dense semantic vectors capture high-level conceptual similarity, they can struggle with exact keyword matching (such as specific part numbers, legal clause identifiers, or exact names). Hybrid search combines:
- Dense Vector Search (semantic similarity)
- Sparse BM25 / TF-IDF Retrieval (lexical precision)
The resulting candidate sets are merged using Reciprocal Rank Fusion (RRF) to optimize retrieval recall and precision.

## 5. Grounded Generation & Citation Verification
In the generation phase, retrieved passages are synthesized into a grounded prompt provided to the language model. The model is constrained to generate answers strictly derived from the provided context and inject citation references like [1], [2], and [3]. If the answer is not supported by the context, the system is instructed to refrain from hallucinating and report that no evidence was found.
