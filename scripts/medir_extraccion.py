import sys
import time
from pathlib import Path

from pypdf import PdfReader

# Carpeta a analizar: la que pases como argumento, o data/reportes por defecto
carpeta = Path(sys.argv[1] if len(sys.argv) > 1 else "data/reportes")

print(f"{'archivo':26} {'págs':>5} {'con texto':>10} {'vacías':>7} {'caracteres':>11} {'prom/pág':>9} {'seg':>6}")
for pdf in sorted(carpeta.glob("*.pdf")):
    inicio = time.time()
    reader = PdfReader(pdf)

    # Cuántos caracteres de texto tiene cada página
    longitudes = [len((p.extract_text() or "").strip()) for p in reader.pages]
    segundos = time.time() - inicio

    # Una página con menos de 100 caracteres casi seguro es imagen, portada o separador
    vacias = [num for num, n in enumerate(longitudes, start=1) if n < 100]
    total = sum(longitudes)
    con_texto = len(longitudes) - len(vacias)

    print(f"{pdf.name:26} {len(longitudes):>5} {con_texto:>10} {len(vacias):>7} "
          f"{total:>11,} {total // len(longitudes):>9,} {segundos:>6.1f}")
    if vacias:
        muestra = vacias[:20]
        extra = " ..." if len(vacias) > 20 else ""
        print(f"   páginas casi vacías: {muestra}{extra}")