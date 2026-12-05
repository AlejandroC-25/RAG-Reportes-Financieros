from ialab.embeddings import OllamaEmbedder

embedder = OllamaEmbedder(model="bge-m3")

frases = [
    "La utilidad neta de la empresa cayó 10% este trimestre",
    "Las ganancias de la compañía bajaron en el último periodo",
    "El proveedor entregó tarde la orden de compra",
    "Receta tradicional de enchiladas verdes",
]

vectores = embedder.embed(frases)
print("Forma de la matriz:", vectores.shape)  # (4 frases, N números cada una)
print("Primeros 5 números de la frase 1:", vectores[0][:5])
print()

# Buscar: ¿qué frase se parece más a esta pregunta?
pregunta = "¿Cómo le fue financieramente a la empresa?"
v_pregunta = embedder.embed([pregunta])[0]

similitudes = vectores @ v_pregunta  # producto punto = similitud coseno
print(f"Pregunta: {pregunta}\n")
for frase, score in sorted(zip(frases, similitudes), key=lambda x: -x[1]):
    print(f"  {score:.3f}  {frase}")