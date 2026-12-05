from dataclasses import dataclass
from pathlib import Path

from pypdf import PdfReader


@dataclass
class Document:
    """Un pedazo de texto y de dónde salió."""
    text: str
    source: str  # nombre del archivo (y página, si es PDF)


def load_pdf(path):
    """Lee un PDF y devuelve un Document por cada página con texto."""
    reader = PdfReader(str(path))
    docs = []
    for num, page in enumerate(reader.pages, start=1):
        text = (page.extract_text() or "").strip()
        if text:
            docs.append(Document(text=text, source=f"{path.name} p.{num}"))
    return docs


def load_folder(folder):
    """Lee todos los .pdf, .txt y .md de una carpeta."""
    docs = []
    for path in sorted(Path(folder).rglob("*")):
        ext = path.suffix.lower()
        if not path.is_file():
            continue
        if ext == ".pdf":
            docs.extend(load_pdf(path))
        elif ext in (".txt", ".md"):
            text = path.read_text(encoding="utf-8", errors="ignore").strip()
            if text:
                docs.append(Document(text=text, source=path.name))
    return docs