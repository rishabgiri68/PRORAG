import os
import re
import json
import requests
from typing import Dict, Any, List

class BaseLLM:
    def generate(self, prompt: str, system_prompt: str = "") -> str:
        raise NotImplementedError


class LocalSynthesizer(BaseLLM):
    """
    Built-in intelligent extractive and synthesis RAG engine.
    Produces strictly grounded answers with citations [1], [2], [3] without external API keys.
    """
    def generate(self, prompt: str, system_prompt: str = "") -> str:
        # Extract context and query from standard RAG prompt format
        context_match = re.search(r"Context:\s*[-=]+\s*(.*?)\s*[-=]+\s*Question:", prompt, re.DOTALL | re.IGNORECASE)
        query_match = re.search(r"Question:\s*(.*?)\s*(?:Answer:|$)", prompt, re.DOTALL | re.IGNORECASE)

        context_text = context_match.group(1).strip() if context_match else ""
        query = query_match.group(1).strip() if query_match else ""

        if not context_text or not query:
            return "No sufficient context was provided to answer the question."

        # Parse context items: [1] ... [2] ...
        sources = re.findall(r"\[(\d+)\]\s*(.*?)(?=\[\d+\]|$)", context_text, re.DOTALL)
        if not sources:
            return f"Based on the provided documents: {context_text[:300]}... [1]"

        query_words = set(re.findall(r"\w{3,}", query.lower()))
        matched_sentences = []

        for src_num, content in sources:
            sentences = re.split(r"(?<=[.!?])\s+", content.strip())
            for sent in sentences:
                sent_clean = sent.strip()
                if len(sent_clean) < 15:
                    continue
                sent_words = set(re.findall(r"\w{3,}", sent_clean.lower()))
                overlap = query_words.intersection(sent_words)
                if overlap:
                    score = len(overlap) / (len(sent_words) ** 0.5 + 1)
                    matched_sentences.append((score, int(src_num), sent_clean))

        matched_sentences.sort(key=lambda x: x[0], reverse=True)

        if not matched_sentences:
            first_num, first_content = sources[0]
            summary_snip = first_content.strip()[:220].rsplit(" ", 1)[0]
            return f"According to the indexed documents, {summary_snip}. [{first_num}]"

        # Build synthesized answer with citations
        selected = matched_sentences[:4]
        # Re-sort in original flow
        selected.sort(key=lambda x: x[1])

        paragraphs = []
        cited = set()
        for _, num, text in selected:
            cited.add(num)
            clean_text = text.rstrip(".")
            paragraphs.append(f"{clean_text} [{num}].")

        answer = " ".join(paragraphs)
        return answer


class OpenAILLM(BaseLLM):
    def __init__(self, api_key: str, model: str = "gpt-4o-mini", base_url: str = "https://api.openai.com/v1"):
        self.api_key = api_key
        self.model = model
        self.base_url = base_url.rstrip("/")

    def generate(self, prompt: str, system_prompt: str = "") -> str:
        headers = {
            "Content-Type": "application/json",
            "Authorization": f"Bearer {self.api_key}"
        }
        messages = []
        if system_prompt:
            messages.append({"role": "system", "content": system_prompt})
        messages.append({"role": "user", "content": prompt})

        resp = requests.post(
            f"{self.base_url}/chat/completions",
            headers=headers,
            json={
                "model": self.model,
                "messages": messages,
                "temperature": 0.2,
            },
            timeout=60
        )
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]


class GeminiLLM(BaseLLM):
    def __init__(self, api_key: str, model: str = "gemini-2.0-flash"):
        self.api_key = api_key
        self.model = model

    def generate(self, prompt: str, system_prompt: str = "") -> str:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateContent?key={self.api_key}"
        headers = {"Content-Type": "application/json"}
        
        full_prompt = f"{system_prompt}\n\n{prompt}" if system_prompt else prompt
        payload = {
            "contents": [
                {
                    "parts": [{"text": full_prompt}]
                }
            ],
            "generationConfig": {
                "temperature": 0.2,
            }
        }
        resp = requests.post(url, headers=headers, json=payload, timeout=60)
        resp.raise_for_status()
        data = resp.json()
        return data["candidates"][0]["content"]["parts"][0]["text"]


class OllamaLLM(BaseLLM):
    def __init__(self, model: str = "llama3", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url.rstrip("/")

    def generate(self, prompt: str, system_prompt: str = "") -> str:
        url = f"{self.base_url}/api/generate"
        payload = {
            "model": self.model,
            "prompt": f"{system_prompt}\n\n{prompt}" if system_prompt else prompt,
            "stream": False,
        }
        resp = requests.post(url, json=payload, timeout=60)
        resp.raise_for_status()
        return resp.json().get("response", "")


class UnifiedLLM(BaseLLM):
    def __init__(
        self,
        provider: str = "auto",
        api_key: str = "",
        model_name: str = "auto",
        custom_base_url: str = "http://localhost:20128/v1"
    ):
        self.provider = provider
        self.api_key = api_key or os.getenv("API_KEY", "")
        self.model_name = model_name
        self.custom_base_url = custom_base_url
        self.local_synthesizer = LocalSynthesizer()

    def generate(self, prompt: str, system_prompt: str = "") -> str:
        # Check provider
        provider = self.provider.lower()
        
        # Auto-detection
        if provider == "auto":
            if os.getenv("GEMINI_API_KEY") or (self.api_key and "AIza" in self.api_key):
                provider = "gemini"
            elif os.getenv("OPENAI_API_KEY") or (self.api_key and self.api_key.startswith("sk-")):
                provider = "openai"
            else:
                provider = "local"

        try:
            if provider == "gemini":
                key = self.api_key or os.getenv("GEMINI_API_KEY", "")
                model = self.model_name if self.model_name != "auto" else "gemini-2.0-flash"
                client = GeminiLLM(api_key=key, model=model)
                return client.generate(prompt, system_prompt)

            elif provider == "openai":
                key = self.api_key or os.getenv("OPENAI_API_KEY", "")
                model = self.model_name if self.model_name != "auto" else "gpt-4o-mini"
                client = OpenAILLM(api_key=key, model=model)
                return client.generate(prompt, system_prompt)

            elif provider == "custom":
                # OmniRoute or custom OpenAI-compatible server
                model = self.model_name if self.model_name != "auto" else "kr/claude-sonnet-4.5"
                client = OpenAILLM(api_key=self.api_key or "sk-dummy", model=model, base_url=self.custom_base_url)
                return client.generate(prompt, system_prompt)

            elif provider == "ollama":
                model = self.model_name if self.model_name != "auto" else "llama3"
                client = OllamaLLM(model=model, base_url=self.custom_base_url)
                return client.generate(prompt, system_prompt)

        except Exception as e:
            # Fallback gracefully to local synthesizer with note
            local_ans = self.local_synthesizer.generate(prompt, system_prompt)
            return f"{local_ans}\n\n*(Note: Generated via Local Synthesizer due to remote LLM error: {str(e)[:120]})*"

        return self.local_synthesizer.generate(prompt, system_prompt)
