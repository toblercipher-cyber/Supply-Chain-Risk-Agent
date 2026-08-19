import re
from engine.state import Agent_State
from Rag.DB_rag import query_db
from utils.errors import RetrievalError


def postgres_retriever(state: Agent_State) -> Agent_State:
    """Fetches structured shipment/supplier records from PostgreSQL."""

    raw_query = state.get("original_query") or state["user_Query"]
    # Extract first integer from query (shipment ID is integer in DB)
    match = re.search(r'\d+', raw_query)
    if not match:
        # No valid shipment ID in query - return empty results gracefully
        return {"extracted_DB_text": []}
    shipment_id = match.group()
    records = query_db(shipment_id)

    return {"extracted_DB_text": records}