from typing import List
from app.ingestion.parser import DocumentChunk

class RecursiveTextSplitter:
    def __init__(self, chunk_size: int = 800, chunk_overlap: int = 150):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap
        self.separators = ["\n\n", "\n", ". ", "? ", "! ", "; ", " ", ""]

    def _split_text(self, text: str, separators: List[str]) -> List[str]:
        final_chunks = []
        if not separators:
            return [text[i:i + self.chunk_size] for i in range(0, len(text), self.chunk_size - self.chunk_overlap)]

        separator = separators[0]
        remaining_separators = separators[1:]
        splits = text.split(separator) if separator else list(text)

        current_chunk = []
        current_len = 0

        for split in splits:
            item_len = len(split) + len(separator)
            if current_len + item_len <= self.chunk_size:
                current_chunk.append(split)
                current_len += item_len
            else:
                if current_chunk:
                    chunk_text = separator.join(current_chunk).strip()
                    if chunk_text:
                        final_chunks.append(chunk_text)
                    # Handle overlap by keeping tail elements
                    overlap_len = 0
                    overlap_elements = []
                    for el in reversed(current_chunk):
                        if overlap_len + len(el) <= self.chunk_overlap:
                            overlap_elements.insert(0, el)
                            overlap_len += len(el)
                        else:
                            break
                    current_chunk = overlap_elements + [split]
                    current_len = sum(len(el) for el in current_chunk) + len(separator) * len(current_chunk)
                else:
                    if remaining_separators:
                        sub_chunks = self._split_text(split, remaining_separators)
                        final_chunks.extend(sub_chunks)
                    else:
                        final_chunks.append(split[:self.chunk_size])

        if current_chunk:
            chunk_text = separator.join(current_chunk).strip()
            if chunk_text:
                final_chunks.append(chunk_text)

        return final_chunks

    def split_documents(self, documents: List[DocumentChunk]) -> List[DocumentChunk]:
        all_chunks = []
        for doc in documents:
            text = doc.page_content.strip()
            if not text:
                continue

            sub_texts = self._split_text(text, self.separators)
            for idx, st in enumerate(sub_texts):
                if len(st.strip()) < 15:
                    continue
                meta = dict(doc.metadata)
                meta["chunk_index"] = idx + 1
                meta["char_count"] = len(st)
                all_chunks.append(DocumentChunk(
                    page_content=st.strip(),
                    metadata=meta
                ))
        return all_chunks


def split_documents(documents: List[DocumentChunk], chunk_size: int = 800, chunk_overlap: int = 150) -> List[DocumentChunk]:
    splitter = RecursiveTextSplitter(chunk_size=chunk_size, chunk_overlap=chunk_overlap)
    return splitter.split_documents(documents)
