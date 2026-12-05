import re
from dataclasses import dataclass


@dataclass
class Chunk:
    """Un fragmento de texto listo para convertirse en embedding."""
    text: str
    source: str  # de qué documento y página viene
    index: int   # número de fragmento dentro de esa página


def renglones_de_traslape(renglones, overlap):
    """Últimos renglones completos que se repiten al inicio del siguiente fragmento.

    Se recorren de abajo hacia arriba y se suman mientras el texto unido
    no supere `overlap` caracteres. Si el último renglón por sí solo ya
    es más largo que overlap, no se repite nada.
    """
    if overlap <= 0 or not renglones:
        return []
    if len(renglones[-1]) > overlap:
        return []

    elegidos = []
    for renglon in reversed(renglones):
        candidato = [renglon, *elegidos]
        # La longitud cuenta el texto tal como se pega, con sus saltos de línea.
        if len("\n".join(candidato)) > overlap:
            break
        elegidos = candidato
    return elegidos


def chunk_text(text, size=800, overlap=150):
    """Parte un texto en fragmentos de ~size caracteres, respetando párrafos y renglones."""
    # 1. Separar en renglones (en PDFs, cada renglón suele ser una idea o fila de tabla)
    lines = [l.strip() for l in re.split(r"\n+", text) if l.strip()]

    chunks = []
    actuales = []  # renglones del fragmento que se está armando
    for line in lines:
        texto_actual = "\n".join(actuales)
        # 2. Si el renglón cabe en el fragmento actual, se agrega
        if len(texto_actual) + len(line) + 1 <= size:
            actuales.append(line)
        else:
            # 3. Si no cabe, se cierra el fragmento y se empieza otro
            #    con renglones completos del final del anterior (traslape)
            if actuales:
                chunks.append(texto_actual)
            actuales = renglones_de_traslape(actuales, overlap)
            actuales.append(line)
    if actuales:
        chunks.append("\n".join(actuales))
    return chunks


def chunk_documents(docs, size=800, overlap=150, min_chars=150):
    """Aplica chunk_text a una lista de Document y conserva la fuente.

    Descarta fragmentos con menos de min_chars caracteres. El index de
    los que se conservan sigue siendo 0, 1, 2... dentro de cada source.
    """
    chunks = []
    for doc in docs:
        indice = 0
        for text in chunk_text(doc.text, size, overlap):
            if len(text) < min_chars:
                continue
            chunks.append(Chunk(text=text, source=doc.source, index=indice))
            indice += 1
    return chunks
