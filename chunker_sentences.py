import re

def chunk_text(text, chunk_size, overlap):
    sentences = re.split(r"(?<=[.!?])\s+", text)
    chunks, current, length = [], [], 0
    for s in sentences:
        if current and length + len(s) > chunk_size:
            chunks.append(" ".join(current))
            kept, kept_len = [], 0
            for prev in reversed(current):
                if kept_len + len(prev) > overlap:
                    break
                kept.insert(0, prev)
                kept_len += len(prev)
            current, length = kept, kept_len
        current.append(s)
        length += len(s) + 1
    if current:
        chunks.append(" ".join(current))
    return chunks