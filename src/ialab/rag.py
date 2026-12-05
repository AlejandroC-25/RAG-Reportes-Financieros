SYSTEM_PROMPT = (
    "Eres un analista que responde preguntas usando ÚNICAMENTE el contexto proporcionado.\n"
    "Reglas:\n"
    "1. Cita la fuente de cada dato con su número entre corchetes, por ejemplo [1].\n"
    "2. Si la respuesta no está en el contexto, responde: "
    "'No encontré esa información en los documentos.'\n"
    "3. No inventes cifras. Responde en español, de forma clara y breve.\n"
    "4. Las tablas financieras suelen tener varios grupos de columnas por periodo "
    "(por ejemplo, un acumulado del año y un trimestre), cada uno con su año actual, "
    "año anterior y variación. Antes de dar una cifra, identifica en el encabezado "
    "qué grupo de columnas corresponde al periodo de la pregunta y toma el número "
    "de esa posición. Menciona el periodo en tu respuesta."
)


class RAGPipeline:
    """Une recuperación (R), armado del prompt (A) y generación (G)."""

    def __init__(self, embedder, store, llm, k=4):
        self.embedder = embedder
        self.store = store
        self.llm = llm
        self.k = k

    def retrieve(self, question):
        """R: los k fragmentos más parecidos a la pregunta."""
        query_vector = self.embedder.embed([question])[0]
        return self.store.search(query_vector, self.k)

    def build_prompt(self, question, hits):
        """A: arma el prompt con los fragmentos numerados."""
        context = "\n\n".join(
            f"[{n}] (Fuente: {chunk.source})\n{chunk.text}"
            for n, (chunk, score) in enumerate(hits, start=1)
        )
        return f"CONTEXTO:\n{context}\n\nPREGUNTA: {question}"

    def ask(self, question):
        """R + A + G: devuelve la respuesta y las fuentes usadas."""
        hits = self.retrieve(question)
        prompt = self.build_prompt(question, hits)
        answer = self.llm.chat([{"role": "user", "content": prompt}], system=SYSTEM_PROMPT)
        sources = [(n, chunk.source, score) for n, (chunk, score) in enumerate(hits, start=1)]
        return answer, sources