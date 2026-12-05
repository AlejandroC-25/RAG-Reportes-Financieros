import sys
import time

import numpy as np

from ialab.chunking import chunk_documents
from ialab.embeddings import OllamaEmbedder
from ialab.loaders import load_folder
from ialab.vectorstore import NumpyVectorStore

# Uso: python scripts\indexar.py <carpeta_documentos> <carpeta_indice>
carpeta = sys.argv[1] if len(sys.argv) > 1 else "data/docs"
destino = sys.argv[2] if len(sys.argv) > 2 else "data/index"
tamano = int(sys.argv[3]) if len(sys.argv) > 3 else 800

inicio = time.time()
docs = load_folder(carpeta)
chunks = chunk_documents(docs, size=tamano, overlap=150)
print(f"{len(docs)} páginas  →  {len(chunks)} fragmentos")

# Embeddings en lotes de 32, para no saturar a Ollama y ver el avance
embedder = OllamaEmbedder()
lotes = []
for i in range(0, len(chunks), 32):
    lote = chunks[i:i + 32]
    lotes.append(embedder.embed([c.text for c in lote]))
    print(f"  embeddings: {min(i + 32, len(chunks))}/{len(chunks)}", end="\r")

store = NumpyVectorStore()
store.add(chunks, np.vstack(lotes))
store.save(destino)
print(f"\nÍndice guardado en {destino}  ({time.time() - inicio:.0f} segundos)")