import sys

from pypdf import PdfReader

# Uso: python scripts\ver_pagina.py <archivo.pdf> <número de página>
archivo = sys.argv[1]
pagina = int(sys.argv[2])

texto = PdfReader(archivo).pages[pagina - 1].extract_text()
print(f"=== {archivo} — página {pagina} — {len(texto)} caracteres ===\n")
print(texto)