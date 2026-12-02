import time
import re
from typing import Dict, Any, List
from app.retrieval.retriever import Retriever
from app.generation.llm import UnifiedLLM

class RAGPipeline:
    def __init__(self, retriever: Retriever, llm: UnifiedLLM):
        self.retriever = retriever
        self.llm = llm

    def ask(self, query: str, k: int = 3, hybrid: bool = True) -> Dict[str, Any]:
        start_time = time.time()

        # 1. Retrieve top-k chunks
        sources = self.retriever.retrieve(query=query, k=k, hybrid=hybrid)

        if not sources:
            elapsed = time.time() - start_time
            return {
                "query": query,
                "answer": "No relevant documents found in the library. Please upload a PDF or document first to ask questions.",
                "findings": [],
                "sources": [],
                "cited_sources": [],
                "confidence": 0.0,
                "latency": f"{elapsed:.2f}s",
                "model_used": self.llm.provider
            }

        # 2. Build numbered context
        context_blocks = []
        for src in sources:
            context_blocks.append(f"[{src['rank']}] (Source: {src['source']}, Page: {src['page']})\n{src['content']}")

        context_str = "\n\n".join(context_blocks)

        # 3. Grounded Prompt
        system_prompt = (
            "You are an expert Research Knowledge Assistant. "
            "Your task is to answer user questions truthfully and accurately using ONLY the provided context passages. "
            "Always include numbered citation markers like [1], [2], or [3] for every factual statement."
        )

        prompt = f"""You are a document question-answering assistant.

Answer the question using ONLY the context provided below.
When using information from the context, cite the source number using citations like [1], [2], or [3].
Every factual statement from the context should include the appropriate citation.
If the answer is not present in the context, say:
"I couldn't find the answer in the provided documents."

Do not invent information.
Do not create citations that are not present in the context.

Context:
----------------
{context_str}
----------------

Question:
{query}

Answer:"""

        # 4. Generate answer
        answer = self.llm.generate(prompt=prompt, system_prompt=system_prompt)

        # 5. Extract citations [1], [2], etc.
        cited_numbers = [int(num) for num in re.findall(r"\[(\d+)\]", answer)]
        cited_unique = sorted(list(set(cited_numbers)))

        # 6. Extract key findings / summary points
        sentences = re.split(r"(?<=[.!?])\s+", answer.strip())
        findings = [s.strip() for s in sentences if len(s.strip()) > 25 and ("[" in s or len(sentences) <= 3)][:4]

        # 7. Confidence estimation
        if sources:
            avg_score = sum(s["score"] for s in sources[:len(cited_unique) or 1]) / max(len(cited_unique), 1)
            confidence = round(min(0.98, max(0.40, avg_score + 0.15)), 2)
        else:
            confidence = 0.0

        elapsed = time.time() - start_time

        return {
            "query": query,
            "answer": answer,
            "findings": findings,
            "sources": sources,
            "cited_sources": cited_unique,
            "confidence": confidence,
            "latency": f"{elapsed:.2f}s",
            "model_used": self.llm.provider
        }
