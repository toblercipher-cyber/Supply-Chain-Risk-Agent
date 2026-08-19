import re
from engine.state import Agent_State
from Rag.DB_rag import query_db
from Rag.Document_rag import build_retriever


def targeted_retrieval(state: Agent_State) -> Agent_State:
    """Re-retrieves from the same source using the re-optimized query,
    targeting the evidence gap identified by Evidence Evaluator."""

    if state["selected_source"] == "postgres":
        # Extract integer shipment ID from optimized query
        match = re.search(r'\d+', state["user_Query"])
        if not match:
            return {"extracted_DB_text": []}
        shipment_id = match.group()
        records = query_db(shipment_id)
        return {"extracted_DB_text": records}

    retriever = build_retriever(state["uploaded_document"])
    chunks = retriever.invoke(state["user_Query"])
    return {"extracted_RAG_text": [c.page_content for c in chunks]}