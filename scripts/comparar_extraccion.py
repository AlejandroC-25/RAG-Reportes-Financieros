"""Compara tres formas de sacar texto de los PDF en data/docs.

No recalcula nada del índice: solo lee los archivos y cuenta errores
de palabras pegadas. Si un método falla en una página, se avisa y se sigue.
"""

import re
from pathlib import Path

import pymupdf
from pypdf import PdfReader

CARPETA = Path("data/docs")
# Palabras que quedan unidas cuando la extracción no respeta los huecos.
ERRORES = [
    "querefleja",
    "algodónpuede",
    "NVTXNova",
    "S.A.B.Resumen",
    "valuaciónNova",
]
MUESTRA = "2_Analisis_Accion_NVTX.pdf"


def sin_espacios_extra(texto):
    """Colapsa espacios y tabuladores repetidos. Conserva los saltos de línea."""
    return re.sub(r"[ \t]{2,}", " ", texto)


def contar_errores(texto):
    """Veces que aparece cada error, también en el texto sin espacios extra.

    Se toma el máximo de las dos lecturas para no contar dos veces lo mismo.
    Un salto de línea no se borra: separar renglones no es pegar palabras.
    """
    limpio = sin_espacios_extra(texto)
    conteo = {}
    for error in ERRORES:
        conteo[error] = max(texto.count(error), limpio.count(error))
    return conteo


def extraer_pagina(nombre, funcion, archivo, numero):
    """Ejecuta un método. Si falla, imprime el error y devuelve cadena vacía."""
    try:
        texto = funcion()
        return texto or ""
    except Exception as exc:
        print(f"{nombre} falló en {archivo} página {numero}: {exc}")
        return ""


# Texto acumulado de cada método, y la página que se muestra al final.
acumulado = {"pypdf": [], "pypdf layout": [], "pymupdf": []}
muestra = {}

for pdf in sorted(CARPETA.glob("*.pdf")):
    reader = PdfReader(str(pdf))
    try:
        doc = pymupdf.open(pdf)
    except Exception as exc:
        print(f"pymupdf falló al abrir {pdf.name}: {exc}")
        doc = None

    for i, page in enumerate(reader.pages, start=1):
        normal = extraer_pagina(
            "pypdf", lambda p=page: p.extract_text(), pdf.name, i
        )
        layout = extraer_pagina(
            "pypdf layout",
            lambda p=page: p.extract_text(extraction_mode="layout"),
            pdf.name,
            i,
        )
        if doc is None:
            mupdf = ""
        else:
            mupdf = extraer_pagina(
                "pymupdf", lambda d=doc, n=i: d[n - 1].get_text(), pdf.name, i
            )

        acumulado["pypdf"].append(normal)
        acumulado["pypdf layout"].append(layout)
        acumulado["pymupdf"].append(mupdf)

        # Guardar la página 1 del PDF de muestra para verla a simple vista.
        if pdf.name == MUESTRA and i == 1:
            muestra = {
                "pypdf": normal,
                "pypdf layout": layout,
                "pymupdf": mupdf,
            }

    if doc is not None:
        doc.close()

# --- Tabla resumen ---
print("=== Resumen por método ===")
print(f"{'método':<14}  {'caracteres':>11}  {'errores':>7}  cuáles")
for nombre, partes in acumulado.items():
    # Un salto entre páginas evita que el final de una se pegue con la siguiente.
    # El salto entre páginas solo separa el conteo; no forma parte del texto extraído.
    texto = "\n".join(partes)
    conteo = contar_errores(texto)
    total = sum(conteo.values())
    encontrados = [f"{error} ({veces})" for error, veces in conteo.items() if veces]
    cuales = ", ".join(encontrados) if encontrados else "ninguno"
    caracteres = sum(len(parte) for parte in partes)
    print(f"{nombre:<14}  {caracteres:>11}  {total:>7}  {cuales}")

# --- Muestra de una página ---
print(f"\n=== Página 1 de {MUESTRA} (primeros 400 caracteres) ===")
if not muestra:
    print(f"No se encontró {MUESTRA} en {CARPETA}.")
else:
    for nombre in acumulado:
        print(f"\n--- {nombre} ---")
        print(muestra[nombre][:400])
