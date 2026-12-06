import json
from dataclasses import asdict
from pathlib import Path

import numpy as np

from .chunking import Chunk


class NumpyVectorStore:
    """Base de datos vectorial mínima: guarda fragmentos y sus vectores."""

    def __init__(self):
        self.vectors = None  # matriz: una fila por fragmento
        self.chunks = []     # lista de Chunk, en el mismo orden que las filas

    def add(self, chunks, vectors):
        """Agrega fragmentos con sus vectores."""
        if self.vectors is None:
            self.vectors = vectors
        else:
            self.vectors = np.vstack([self.vectors, vectors])
        self.chunks.extend(chunks)

    def search(self, query_vector, k=4, source_prefix=None):
        """Devuelve los k fragmentos más parecidos. Si hay source_prefix, solo busca en esos documentos."""
        scores = self.vectors @ query_vector

        if source_prefix:
            # Los fragmentos de otros documentos quedan con -infinito: nunca ganan
            mask = np.array([c.source.startswith(source_prefix) for c in self.chunks])
            scores = np.where(mask, scores, -np.inf)

        top = np.argsort(-scores)[:k]
        return [(self.chunks[i], float(scores[i])) for i in top if np.isfinite(scores[i])]

    def save(self, folder):
        """Guarda el índice en disco, para no recalcular embeddings cada vez."""
        folder = Path(folder)
        folder.mkdir(parents=True, exist_ok=True)
        np.save(folder / "vectors.npy", self.vectors)
        data = [asdict(c) for c in self.chunks]
        (folder / "chunks.json").write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

    @classmethod
    def load(cls, folder):
        """Carga un índice guardado."""
        folder = Path(folder)
        store = cls()
        store.vectors = np.load(folder / "vectors.npy")
        data = json.loads((folder / "chunks.json").read_text(encoding="utf-8"))
        store.chunks = [Chunk(**c) for c in data]
        return store