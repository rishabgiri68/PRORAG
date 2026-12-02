import re
import csv
import json
from pathlib import Path
from typing import List, Dict, Any

class DocumentChunk:
    def __init__(self, page_content: str, metadata: Dict[str, Any] = None):
        self.page_content = page_content
        self.metadata = metadata or {}

    def to_dict(self):
        return {
            "page_content": self.page_content,
            "metadata": self.metadata
        }


def _extract_pdf_pypdf(file_path: Path) -> List[DocumentChunk]:
    import pypdf
    reader = pypdf.PdfReader(str(file_path))
    chunks = []
    for idx, page in enumerate(reader.pages):
        text = page.extract_text() or ""
        if text.strip():
            chunks.append(DocumentChunk(
                page_content=text.strip(),
                metadata={"source": file_path.name, "page": idx + 1, "type": "pdf"}
            ))
    return chunks


def _extract_pdf_pure_fallback(file_path: Path) -> List[DocumentChunk]:
    """Lightweight pure-python PDF text extraction fallback when pypdf is not available."""
    content = file_path.read_bytes()
    chunks = []
    
    # Try finding stream objects containing text
    streams = re.findall(b"stream[\r\n]+(.*?)[\r\n]+endstream", content, re.DOTALL)
    extracted_text = []
    
    for stream in streams:
        # Check for uncompressed text sequences: (text) Tj or [(text)] TJ
        matches = re.findall(rb"\((.*?)\)\s*(?:Tj|'|\")", stream)
        if matches:
            line = b" ".join(matches).decode("latin-1", errors="ignore")
            line = re.sub(r"\s+", " ", line).strip()
            if len(line) > 10:
                extracted_text.append(line)
        else:
            # Also check text in hex <hex> Tj
            hex_matches = re.findall(rb"<([0-9a-fA-F]+)>\s*Tj", stream)
            if hex_matches:
                try:
                    line = bytes.fromhex(b"".join(hex_matches).decode()).decode("latin-1", errors="ignore")
                    if len(line) > 10:
                        extracted_text.append(line)
                except Exception:
                    pass

    full_text = "\n\n".join(extracted_text)
    if not full_text.strip():
        # Fallback to readable ASCII string extraction
        ascii_strings = re.findall(rb"[A-Za-z0-9 ,.;:!?'\"\-\(\)]{4,}", content)
        filtered = [s.decode("latin-1", errors="ignore") for s in ascii_strings if len(s) > 15]
        full_text = "\n".join(filtered[:200])

    if full_text.strip():
        chunks.append(DocumentChunk(
            page_content=full_text,
            metadata={"source": file_path.name, "page": 1, "type": "pdf"}
        ))
    return chunks


def parse_document(file_path: str) -> List[DocumentChunk]:
    """Parse document of any supported format into DocumentChunks."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    ext = path.suffix.lower()
    filename = path.name

    if ext == ".pdf":
        try:
            return _extract_pdf_pypdf(path)
        except Exception:
            return _extract_pdf_pure_fallback(path)

    elif ext in [".txt", ".md", ".markdown"]:
        text = path.read_text(encoding="utf-8", errors="ignore")
        return [DocumentChunk(
            page_content=text,
            metadata={"source": filename, "page": 1, "type": ext.lstrip(".")}
        )]

    elif ext == ".json":
        text = path.read_text(encoding="utf-8", errors="ignore")
        try:
            data = json.loads(text)
            formatted = json.dumps(data, indent=2)
        except Exception:
            formatted = text
        return [DocumentChunk(
            page_content=formatted,
            metadata={"source": filename, "page": 1, "type": "json"}
        )]

    elif ext == ".csv":
        text = path.read_text(encoding="utf-8", errors="ignore")
        lines = []
        reader = csv.reader(text.splitlines())
        for row in reader:
            lines.append(" | ".join(row))
        return [DocumentChunk(
            page_content="\n".join(lines),
            metadata={"source": filename, "page": 1, "type": "csv"}
        )]

    else:
        # Default text fallback
        text = path.read_text(encoding="utf-8", errors="ignore")
        return [DocumentChunk(
            page_content=text,
            metadata={"source": filename, "page": 1, "type": "text"}
        )]
