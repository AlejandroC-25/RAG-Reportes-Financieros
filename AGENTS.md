# Reglas del proyecto ia-lab

## Qué es

Laboratorio de IA para aprender a construir sistemas RAG y agentes desde cero,

sin frameworks. Corre 100% local con Ollama en Windows (RTX 5060, 8 GB VRAM).

Más adelante se aplicará a finanzas y análisis de datos.

## Estructura (no mover ni renombrar sin que se pida)

- `src/ialab/` — paquete principal

  - `llm.py` — OllamaLLM. Interfaz: `chat(messages, system=None) -> str`

  - `embeddings.py` — OllamaEmbedder (bge-m3). Interfaz: `embed(texts) -> np.ndarray` normalizado

  - `loaders.py` — `Document(text, source)` y `load_folder(folder)`

  - `chunking.py` — `Chunk(text, source, index)` y `chunk_documents(docs, size, overlap)`

  - `vectorstore.py` — NumpyVectorStore: `add`, `search(query_vector, k) -> [(Chunk, score)]`, `save`, `load`

  - `rag.py` — RAGPipeline: `retrieve`, `build_prompt`, `ask -> (answer, sources)`

- `scripts/` — scripts para ejecutar y probar

- `data/docs/` — documentos de ejemplo (ficticios)

- `data/index/` — índice generado (no se versiona)

## Reglas para hacer cambios

1. Modifica SOLO los archivos que se mencionan en la tarea. Si crees que hace falta

   tocar otro, pregunta primero.

2. Respeta las interfaces de arriba. Los componentes se inyectan en RAGPipeline;

   no los crees dentro de él.

3. No agregues dependencias nuevas (pip) sin preguntar. Prohibido usar LangChain,

   LlamaIndex u otros frameworks de RAG/agentes: el objetivo es entender cada pieza.

4. Cambios pequeños y fáciles de revisar. Nada de refactorizaciones no pedidas.

5. Código simple y legible: es un proyecto de aprendizaje. Comentarios y docstrings

   en español.

6. Al terminar, explica en 3 a 5 viñetas qué cambiaste y cómo probarlo.

7. No hagas commits ni ejecutes comandos de git.

## Entorno

- Windows + PowerShell, Python 3.12, entorno virtual en `C:\maestria\.venv`

- Instalación del paquete: `pip install -e .`

- Modelos de Ollama: `qwen2.5:7b` (LLM) y `bge-m3` (embeddings)

- Ejecutar scripts desde la raíz: `python scripts\nombre.py`

## Datos

Nunca agregues documentos reales, confidenciales o de trabajo al repositorio.