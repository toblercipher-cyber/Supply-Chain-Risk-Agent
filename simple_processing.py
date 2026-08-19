from engine.state import Agent_State
from Rag.Document_rag import build_retriever


def simple_processing(state: Agent_State) -> Agent_State:
    """Independent lightweight processing for an irrelevant document the
    user chose to proceed with anyway. Does NOT touch the main pipeline."""

    doc_path = state["uploaded_document"]
    retriever = build_retriever(doc_path)
    chunks = retriever.invoke(state["user_Query"])

    return {"extracted_RAG_text": [c.page_content for c in chunks]}