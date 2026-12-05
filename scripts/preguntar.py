import sys
from ialab.embeddings import OllamaEmbedder
from ialab.llm import OllamaLLM
from ialab.rag import RAGPipeline
from ialab.vectorstore import NumpyVectorStore

# Carga el índice que creaste en el Paso 5 (no recalcula embeddings)
rag = RAGPipeline(
    embedder=OllamaEmbedder(),
    store=NumpyVectorStore.load(sys.argv[1] if len(sys.argv) > 1 else "data/index"),
    llm=OllamaLLM(),
)

print(" Pregúntale a tus documentos (Enter vacío para salir)\n")
while True:
    question = input("❓ ").strip()
    if not question:
        break
    answer, sources = rag.ask(question)
    print(f"\n {answer}\n")
    print("   Fuentes consultadas:")
    for n, source, score in sources:
        print(f"   [{n}] {source}  (similitud {score:.3f})")
    print()