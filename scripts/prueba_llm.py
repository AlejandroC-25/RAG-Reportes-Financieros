from ialab.llm import OllamaLLM

llm = OllamaLLM()

# Prueba 1: pregunta simple
print("PRUEBA 1: pregunta simple")
print(llm.chat([{"role": "user", "content": "¿Qué es el EBITDA? En 2 líneas."}]))
print("-" * 60)

# Prueba 2: el system prompt cambia el comportamiento
print("PRUEBA 2: con system prompt")
print(llm.chat(
    [{"role": "user", "content": "¿Qué es el EBITDA?"}],
    system="Responde como si le explicaras a un niño de 10 años, en una sola frase.",
))
print("-" * 60)

# Prueba 3: la "memoria" es solo el historial que mandamos
print("PRUEBA 3: memoria con historial")
historial = [

    {"role": "user", "content": "¿Cómo me llamo y en qué área trabajo?"},
]
print(llm.chat(historial))