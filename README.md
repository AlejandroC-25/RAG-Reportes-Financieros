# Analista de reportes financieros con RAG

Sistema RAG (*Retrieval-Augmented Generation*) construido **desde cero, sin LangChain ni LlamaIndex**, que responde preguntas sobre reportes financieros públicos de empresas de la Bolsa Mexicana de Valores, **citando el documento y la página** de cada dato.

Corre **100% local** con Ollama en una laptop con GPU de 8 GB.

![Demo](docs/demo.png)

## ¿Por qué este proyecto?

Los reportes trimestrales y anuales tienen decenas o cientos de páginas, con tablas densas y cifras que se repiten en distintos periodos. El objetivo no era solo "hacer que funcione", sino **entender cada pieza de un RAG y medir con datos cada decisión**.

## Qué hace

- Responde en español y **cita sus fuentes** (`[1] cemex_3t26.pdf p.3`).
- **Filtra por empresa** automáticamente cuando la pregunta la menciona.
- Responde *"No encontré esa información"* en lugar de inventar.
- Incluye una **evaluación automática** que separa los errores de recuperación de los de generación.
- Interfaz web con **Streamlit**.

## Arquitectura

```mermaid
flowchart LR
    A["PDFs"] --> B["Extracción (pypdf)"] --> C["Un fragmento por página"] --> D["Embeddings (bge-m3)"] --> E[("Índice numpy")]
    Q["Pregunta"] --> F{"¿Menciona una empresa?"} --> G["Búsqueda filtrada"]
    E --> G --> H["Prompt con fuentes numeradas"] --> I["LLM (qwen2.5:7b)"] --> J["Respuesta citada"]
```

| Módulo | Responsabilidad |
|---|---|
| `loaders.py` | Lee PDF, TXT y MD, y conserva documento y página |
| `chunking.py` | Fragmenta respetando renglones, con traslape por renglones completos |
| `embeddings.py` | Convierte texto en vectores con `bge-m3` (multilingüe) vía Ollama |
| `vectorstore.py` | Base vectorial mínima en numpy: similitud coseno y filtro por documento |
| `rag.py` | Une recuperación, armado del prompt y generación; detecta la empresa |
| `llm.py` | Cliente de Ollama con contexto configurable |

Cada componente se **inyecta** en `RAGPipeline`, así que cambiar el modelo, los embeddings o la base vectorial no requiere modificar el resto.

## Resultados

Evaluación con preguntas cuya respuesta se verificó a mano en los PDFs, incluidas **preguntas trampa** (datos que no existen en los documentos):

- **R (recuperación):** ¿el dato correcto llegó al modelo?
- **G (generación):** ¿la respuesta contiene el dato correcto?

### Fase 1: 5 preguntas sobre el reporte 3T26 de Cemex

| Experimento | R | G | Conclusión |
|---|---|---|---|
| Línea base: fragmentos de 800 caracteres | 3/4 | 2/5 | Los fragmentos pierden país, columnas y unidades |
| Un fragmento por página + contexto de 8k | 4/4 | 3/5 | Arregla el país y la recuperación |
| Regla en el prompt para leer columnas | 4/4 | 3/5 | Sin efecto |
| Modelo más grande (qwen2.5:14b) | 4/4 | 4/5* | Mejora, pero es inestable en 8 GB de VRAM |

### Fase 2: 10 preguntas sobre Cemex, Arca Continental y Grupo Bimbo

| Experimento | G | Conclusión |
|---|---|---|
| Sin filtro por empresa | — | Atribuyó a Bimbo una cifra de Cemex (pregunta trampa) |
| **Con filtro por empresa** | **8/10** | Resuelve la mezcla de empresas sin afectar las demás preguntas |

Detalle completo en [EXPERIMENTOS.md](EXPERIMENTOS.md).

## Decisiones tomadas con datos

- **Embeddings: `bge-m3` en lugar de `nomic-embed-text`.** Separación entre un texto relevante y uno irrelevante: 0.17 con nomic contra **0.44** con bge-m3, que es multilingüe y entiende mejor el español.
- **Extracción: `pypdf` en lugar de PyMuPDF o el modo layout.** PyMuPDF separaba cada etiqueta de su valor en las tablas; el modo layout duplicaba el texto con espacios. pypdf conserva cada fila en un renglón.
- **Fragmentos por página.** En reportes financieros, el título de la sección (país, segmento) y los encabezados de columnas tienen que viajar junto con la tabla.
- **Modelo de 7B.** El de 14B leyó mejor una tabla, pero falló con errores de memoria en 8 GB de VRAM.

## Limitaciones conocidas

- **Tablas con varios grupos de columnas por periodo** (acumulado vs. trimestre): el modelo a veces toma la columna equivocada. Cuando el periodo está escrito junto a la cifra, en texto, responde correctamente.
- **Datos en gráficas:** no se extraen del PDF.
- **Preguntas comparativas entre empresas:** una sola búsqueda trae fragmentos de una sola empresa.
- **Sin memoria conversacional:** cada pregunta se responde de forma independiente.

## Cómo correrlo

**Requisitos:** Python 3.11+ y [Ollama](https://ollama.com). Se recomienda una GPU con 8 GB, pero no es obligatoria.

```powershell
# 1. Modelos
ollama pull qwen2.5:7b
ollama pull bge-m3

# 2. Instalación
pip install -e ".[ui]"

# 3. Prueba rápida con documentos ficticios incluidos
python scripts/indexar.py data/docs data/index/demo 4000
streamlit run app.py   # en el panel lateral, cambia el índice a data/index/demo
```

**Con reportes reales:** los reportes no se incluyen en el repositorio porque son propiedad de cada empresa. Descárgalos de [bmv.com.mx](https://www.bmv.com.mx) (perfil de la emisora → *Información periódica* → *Reportes anuales*) y guárdalos en `data/reportes/` con el formato `empresa_periodo.pdf` (por ejemplo, `cemex_3t26.pdf`). Lo que va antes del primer `_` se usa como nombre de la empresa para el filtro.

```powershell
python scripts/indexar.py data/reportes data/index/reportes_pag 4000
python scripts/evaluar.py data/index/reportes_pag
```

## Estructura

```
├── app.py                 Interfaz web (Streamlit)
├── src/ialab/             Paquete principal del RAG
├── scripts/               Indexar, preguntar, evaluar y diagnosticar
│   └── tutorial/          Scripts de aprendizaje paso a paso
├── data/docs/             Documentos ficticios de ejemplo
├── data/eval/             Set de evaluación
└── EXPERIMENTOS.md        Registro de experimentos
```

## Próximos pasos

- Transformar las tablas en texto explícito al indexar.
- Descomponer preguntas comparativas en una búsqueda por empresa (el primer paso hacia un agente).
- Normalización Unicode y limpieza de texto repetido (menús y encabezados).
- Comparar el modelo local contra un modelo por API.

## Autor

**TU NOMBRE** — Maestría en Inteligencia Artificial Aplicada, Tecnológico de Monterrey.
[LinkedIn](TU_LINK) · [Portafolio](TU_LINK)