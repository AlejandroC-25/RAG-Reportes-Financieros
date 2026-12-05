from ialab.loaders import load_folder
from ialab.chunking import chunk_documents

docs = load_folder("data/docs")
chunks = chunk_documents(docs, size=400, overlap=80)  # pequeño a propósito, para ver cortes

print(f"{len(docs)} páginas  →  {len(chunks)} fragmentos\n")
for c in chunks:
    print(f"── {c.source} | fragmento {c.index} | {len(c.text)} caracteres ──")
    print(c.text)
    print()