from chunker import chunk_text
print([len(c) for c in chunk_text("x" * 1000, 500, 100)])