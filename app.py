import streamlit as st

from ialab.embeddings import OllamaEmbedder
from ialab.llm import OllamaLLM
from ialab.rag import RAGPipeline
from ialab.vectorstore import NumpyVectorStore

st.set_page_config(page_title="Analista de reportes financieros", page_icon="📊", layout="wide")


@st.cache_resource
def cargar_rag(indice, k):
    """Carga el índice una sola vez y lo reutiliza en cada pregunta."""
    return RAGPipeline(
        embedder=OllamaEmbedder(),
        store=NumpyVectorStore.load(indice),
        llm=OllamaLLM(),
        k=k,
    )


def mostrar_fuentes(fuentes):
    """Panel desplegable con las fuentes consultadas."""
    with st.expander(f"📄 Fuentes consultadas ({len(fuentes)})"):
        for n, source, score in fuentes:
            st.write(f"**[{n}]** {source} — similitud {score:.3f}")


# ---------- Panel lateral ----------
with st.sidebar:
    st.header("⚙️ Configuración")
    indice = st.text_input("Índice", "data/index/reportes_pag")
    k = st.slider("Fragmentos a consultar", min_value=2, max_value=5, value=4)

    try:
        rag = cargar_rag(indice, k)
    except Exception as error:
        st.error(f"No se pudo cargar el índice: {error}")
        st.stop()

    st.success(f"{len(rag.store.chunks)} fragmentos cargados")
    st.caption("Empresas: " + ", ".join(rag.companies))
    st.caption(f"Modelo: {rag.llm.model}")

    if st.button("🗑️ Borrar conversación"):
        st.session_state.historial = []

# ---------- Página principal ----------
st.title("📊 Analista de reportes financieros")
st.caption(
    "Pregunta sobre los reportes de las empresas indexadas. "
    "Si mencionas una empresa, solo se busca en sus documentos. Cada respuesta cita sus fuentes."
)

if "historial" not in st.session_state:
    st.session_state.historial = []

# Volver a dibujar la conversación (Streamlit re-ejecuta el script en cada interacción)
for mensaje in st.session_state.historial:
    with st.chat_message(mensaje["role"]):
        st.markdown(mensaje["content"])
        if mensaje.get("fuentes"):
            mostrar_fuentes(mensaje["fuentes"])

pregunta = st.chat_input("Ej. ¿Cuál fue la utilidad neta de Arca Continental en el segundo trimestre de 2026?")
if pregunta:
    st.session_state.historial.append({"role": "user", "content": pregunta})
    with st.chat_message("user"):
        st.markdown(pregunta)

    with st.chat_message("assistant"):
        empresa = rag.detect_company(pregunta)
        st.caption(f"🔎 Buscando en: **{empresa or 'todas las empresas'}**")

        try:
            with st.spinner("Buscando en los reportes..."):
                respuesta, fuentes = rag.ask(pregunta)
        except Exception as error:
            respuesta, fuentes = f"⚠️ Error al consultar el modelo: {error}", []

        st.markdown(respuesta)
        if fuentes:
            mostrar_fuentes(fuentes)

    st.session_state.historial.append({"role": "assistant", "content": respuesta, "fuentes": fuentes})