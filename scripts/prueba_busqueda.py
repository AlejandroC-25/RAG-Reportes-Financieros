from ialab.loaders import load_folder
from ialab.chunking import chunk_documents
from ialab.embeddings import OllamaEmbedder
from ialab.vectorstore import NumpyVectorStore

# 1. Cargar y partir documentos
chunks = chunk_documents(load_folder("data/docs"), size=800, overlap=150)

# 2. Calcular embeddings y guardarlos en el almacén
embedder = OllamaEmbedder()
store = NumpyVectorStore()
store.add(chunks, embedder.embed([c.text for c in chunks]))
store.save("data/index")
print(f"Índice creado con {len(chunks)} fragmentos y guardado en data/index\n")

# 3. Buscar
preguntas = [
    "¿Cuánto crecieron los ingresos?",
    "¿Cuáles son los principales riesgos de la empresa?",
    "¿Cómo se comportó el precio de la acción?",
]
for p in preguntas:
    print(f"❓ {p}")
    for chunk, score in store.search(embedder.embed([p])[0], k=2):
        print(f"   {score:.3f}  {chunk.source}  →  {chunk.text[:80]!r}")
    print()