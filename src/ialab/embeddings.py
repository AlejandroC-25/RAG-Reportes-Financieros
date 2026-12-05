import numpy as np
import requests


def normalize(vectors):
    """Ajusta cada vector a longitud 1. Así, el producto punto = similitud coseno."""
    norms = np.linalg.norm(vectors, axis=-1, keepdims=True)
    return vectors / np.clip(norms, 1e-12, None)


class OllamaEmbedder:
    """Convierte textos en vectores usando un modelo de embeddings de Ollama."""

    def __init__(self, model="bge-m3", host="http://localhost:11434"):
        self.model = model
        self.host = host

    def embed(self, texts, prefix=""):
        texts = [prefix + t for t in texts]  # <- esta línea agrega el prefijo
        response = requests.post(
            f"{self.host}/api/embed",
            json={"model": self.model, "input": texts},
            timeout=600,
        )
        response.raise_for_status()
        vectors = np.array(response.json()["embeddings"], dtype=np.float32)
        return normalize(vectors)