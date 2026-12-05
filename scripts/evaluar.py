import json
import sys
from pathlib import Path

from ialab.embeddings import OllamaEmbedder
from ialab.llm import OllamaLLM
from ialab.rag import RAGPipeline
from ialab.vectorstore import NumpyVectorStore

# Uso: python scripts\evaluar.py <carpeta_indice> <archivo_preguntas> <modelo> <num_ctx>
indice = sys.argv[1] if len(sys.argv) > 1 else "data/index/reportes"
archivo = sys.argv[2] if len(sys.argv) > 2 else "data/eval/reportes.json"
modelo = sys.argv[3] if len(sys.argv) > 3 else "qwen2.5:7b"
num_ctx = int(sys.argv[4]) if len(sys.argv) > 4 else 8192

rag = RAGPipeline(
    embedder=OllamaEmbedder(),
    store=NumpyVectorStore.load(indice),
    llm=OllamaLLM(model=modelo, num_ctx=num_ctx),
)
print(f"Índice: {indice}  |  Modelo: {rag.llm.model}  |  Contexto: {num_ctx}\n")

casos = json.loads(Path(archivo).read_text(encoding="utf-8"))

aciertos_r = total_r = aciertos_g = 0
for n, caso in enumerate(casos, start=1):
    # Preguntar al RAG; si Ollama falla, se anota el error y se sigue
    try:
        respuesta, fuentes = rag.ask(caso["pregunta"])
    except Exception as error:
        respuesta, fuentes = f"ERROR: {error}", []

    # R: ¿algún fragmento recuperado contiene el dato esperado?
    hits = rag.retrieve(caso["pregunta"])
    if caso["fuente"]:
        total_r += 1
        textos = " ".join(chunk.text.lower() for chunk, _ in hits)
        r_ok = any(e.lower() in textos for e in caso["esperada"])
        aciertos_r += r_ok
        marca_r = "✅" if r_ok else "❌"
    else:
        marca_r = "—"  # pregunta trampa: no hay dato correcto

    # G: ¿la respuesta contiene alguno de los textos esperados?
    g_ok = any(e.lower() in respuesta.lower() for e in caso["esperada"])
    aciertos_g += g_ok
    marca_g = "✅" if g_ok else "❌"

    print(f"{n:>2}. R {marca_r}  G {marca_g}  {caso['pregunta']}")
    print(f"       esperaba: {caso['esperada']}  |  respondió: {respuesta[:120]!r}")

print(f"\nRecuperación: {aciertos_r}/{total_r}   Respuesta correcta: {aciertos_g}/{len(casos)}")