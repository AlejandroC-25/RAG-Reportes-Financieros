"""Revisa la calidad de los fragmentos ya guardados en el índice.

No recalcula embeddings ni llama a Ollama: usa el texto y los vectores
que NumpyVectorStore dejó en disco.
"""

import numpy as np

from ialab.vectorstore import NumpyVectorStore

# Un fragmento "corto" tiene menos caracteres que esto.
MIN_CARACTERES = 200
# Por encima de esto, dos fragmentos se consideran casi duplicados.
UMBRAL_SIMILITUD = 0.95


def una_linea(texto, n=60):
    """Devuelve los primeros n caracteres, sin saltos de línea."""
    return texto[:n].replace("\n", " ")


def subcadena_comun_mas_larga(a, b):
    """Longitud de la subcadena contigua más larga que comparten a y b."""
    # Solo hace falta la fila anterior de la tabla de programación dinámica.
    anterior = [0] * (len(b) + 1)
    mejor = 0
    for ca in a:
        actual = [0] * (len(b) + 1)
        for j, cb in enumerate(b, start=1):
            if ca == cb:
                actual[j] = anterior[j - 1] + 1
                if actual[j] > mejor:
                    mejor = actual[j]
        anterior = actual
    return mejor


def porcentaje_contenido(a, b):
    """Qué porcentaje del texto más corto aparece dentro del otro."""
    if len(a) <= len(b):
        corto, largo = a, b
    else:
        corto, largo = b, a
    if not corto:
        return 0.0
    return 100.0 * subcadena_comun_mas_larga(corto, largo) / len(corto)


store = NumpyVectorStore.load("data/index")
chunks = store.chunks
vectores = np.asarray(store.vectors)
n = len(chunks)

# --- 1. Tabla de todos los fragmentos ---
print("=== Fragmentos ===")
print(f"{'#':>3}  {'source':<52}  {'index':>5}  {'chars':>5}  texto")
for i, c in enumerate(chunks, start=1):
    print(
        f"{i:>3}  {c.source:<52}  {c.index:>5}  {len(c.text):>5}  {una_linea(c.text)}"
    )

# --- 2. Fragmentos demasiado cortos ---
cortos = [(i, c) for i, c in enumerate(chunks, start=1) if len(c.text) < MIN_CARACTERES]
print(f"\n=== Fragmentos cortos (< {MIN_CARACTERES} caracteres) ===")
if cortos:
    for i, c in cortos:
        print(f"  {i:>3}  {c.source}  index {c.index}  {len(c.text)} caracteres")
        print(f"       {una_linea(c.text)}")
else:
    print("  ninguno")

# --- 3. Pares casi duplicados (producto punto de vectores ya normalizados) ---
# La matriz de similitud es simétrica; basta el triángulo superior, sin la diagonal.
similitud = vectores @ vectores.T
casi_duplicados = []
for i in range(n):
    for j in range(i + 1, n):
        score = float(similitud[i, j])
        if score > UMBRAL_SIMILITUD:
            casi_duplicados.append((i + 1, j + 1, score))

print(f"\n=== Casi duplicados (similitud > {UMBRAL_SIMILITUD}) ===")
if casi_duplicados:
    for i, j, score in casi_duplicados:
        a, b = chunks[i - 1], chunks[j - 1]
        print(f"  {i} ({a.source})  ~  {j} ({b.source})  similitud {score:.4f}")
else:
    print("  ninguno")

# --- 4. Traslape entre fragmentos consecutivos de la misma fuente ---
# Se agrupan por source y se comparan los que tienen index seguido (0 con 1, 1 con 2...).
por_fuente = {}
for i, c in enumerate(chunks, start=1):
    por_fuente.setdefault(c.source, []).append((i, c))

print("\n=== Traslape de texto (fragmentos consecutivos de la misma source) ===")
hubo_par = False
for source, grupo in por_fuente.items():
    grupo.sort(key=lambda item: item[1].index)
    for (i, a), (j, b) in zip(grupo, grupo[1:]):
        if b.index != a.index + 1:
            continue
        hubo_par = True
        pct = porcentaje_contenido(a.text, b.text)
        print(
            f"  {i} y {j}  {source}  index {a.index}-{b.index}  "
            f"{pct:.1f}% del texto más corto está en el otro"
        )
if not hubo_par:
    print("  ninguno")

# --- 5. Resumen ---
print("\n=== Resumen ===")
print(f"Total de fragmentos: {n}")
print(f"Fragmentos cortos: {len(cortos)}")
print(f"Pares casi duplicados: {len(casi_duplicados)}")
