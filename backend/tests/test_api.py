import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.api import (
    AskRequest,
    ask_question,
    get_settings,
    health_check,
    list_documents,
    liveness_probe,
    prometheus_metrics,
    readiness_probe,
)


def test_api_direct():
    h = health_check()
    assert h["status"] == "healthy"
    assert "uptime_seconds" in h
    print("Health check OK:", h)

    assert liveness_probe()["status"] == "alive"
    assert readiness_probe()["status"] == "ready"

    metrics_text = prometheus_metrics()
    assert "prorag_uptime_seconds" in metrics_text
    assert "prorag_indexed_chunks" in metrics_text

    s = get_settings()
    assert "top_k" in s
    print("Settings check OK:", s["top_k"])

    docs = list_documents()
    assert "documents" in docs
    print(f"Documents count: {docs['count']}, Chunks: {docs['total_chunks']}")

    req = AskRequest(query="What is parametric memory?")
    ans = ask_question(req)
    assert "answer" in ans
    assert len(ans["sources"]) > 0
    print("Ask response received successfully!")
    print("Answer snippet:", ans["answer"][:120])
    print("Citations:", ans["cited_sources"])


if __name__ == "__main__":
    test_api_direct()
