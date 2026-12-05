import re
from dataclasses import dataclass


@dataclass
class Chunk:
    """Un fragmento de texto listo para convertirse en embedding."""
    text: str
    source: str  # de qué documento y página viene
    index: int   # número de fragmento dentro de esa página


def chunk_text(text, size=800, overlap=150):
    """Parte un texto en fragmentos de ~size caracteres, respetando párrafos y renglones."""
    # 1. Separar en renglones (en PDFs, cada renglón suele ser una idea o fila de tabla)
    lines = [l.strip() for l in re.split(r"\n+", text) if l.strip()]

    chunks = []
    current = ""
    for line in lines:
        # 2. Si el renglón cabe en el fragmento actual, se agrega
        if len(current) + len(line) + 1 <= size:
            current = f"{current}\n{line}" if current else line
        else:
            # 3. Si no cabe, se cierra el fragmento y se empieza otro
            #    repitiendo el final del anterior (traslape)
            if current:
                chunks.append(current)
            tail = current[-overlap:] if overlap and current else ""
            current = f"{tail}\n{line}" if tail else line
    if current:
        chunks.append(current)
    return chunks


def chunk_documents(docs, size=800, overlap=150):
    """Aplica chunk_text a una lista de Document y conserva la fuente."""
    chunks = []
    for doc in docs:
        for i, text in enumerate(chunk_text(doc.text, size, overlap)):
            chunks.append(Chunk(text=text, source=doc.source, index=i))
    return chunks