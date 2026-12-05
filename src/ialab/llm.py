import requests


class OllamaLLM:
    """Cliente mínimo para un modelo local servido por Ollama."""

    def __init__(self, model="qwen2.5:7b", host="http://localhost:11434", temperature=0.2, num_ctx=8192):
        self.model = model
        self.host = host
        self.temperature = temperature  # 0 = preciso y repetible, 1 = más creativo
        self.num_ctx = num_ctx
    def chat(self, messages, system=None):
        # Si hay instrucciones de sistema, van como primer mensaje
        if system:
            messages = [{"role": "system", "content": system}] + messages

        payload = {
            "model": self.model,
            "messages": messages,
            "stream": False,  # esperar la respuesta completa
            "options": {"temperature": self.temperature, "num_ctx": self.num_ctx},
        }
        response = requests.post(f"{self.host}/api/chat", json=payload, timeout=600)
        response.raise_for_status()  # lanza error si Ollama respondió con falla
        return response.json()["message"]["content"]