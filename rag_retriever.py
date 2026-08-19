from engine.state import Agent_State
from Rag.Document_rag import build_retriever


def rag_retriever(state: Agent_State) -> Agent_State:
    """Retrieves relevant chunks from the uploaded document via Chroma."""

    doc_path = state["uploaded_document"]
    retriever = build_retriever(doc_path)
    chunks = retriever.invoke(state["user_Query"])

    return {"extracted_RAG_text": [c.page_content for c in chunks]}