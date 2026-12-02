import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.ingestion.parser import parse_document, DocumentChunk
from app.ingestion.chunker import split_documents

def test_markdown_parsing_and_chunking(tmp_path):
    test_file = tmp_path / "test.md"
    test_file.write_text("# Title\n\nParagraph 1.\n\nParagraph 2 with more words to test splitting properly.", encoding="utf-8")
    
    docs = parse_document(str(test_file))
    assert len(docs) == 1
    assert docs[0].metadata["source"] == "test.md"

    chunks = split_documents(docs, chunk_size=50, chunk_overlap=10)
    assert len(chunks) >= 1
    for c in chunks:
        assert "chunk_index" in c.metadata

if __name__ == "__main__":
    from tempfile import TemporaryDirectory
    with TemporaryDirectory() as tmp:
        test_markdown_parsing_and_chunking(Path(tmp))
    print("Ingestion test passed!")
