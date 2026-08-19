from engine.state import Agent_State

def source_router(state: Agent_State) -> Agent_State:
    """Decides which retrieval branch to use: postgres (structured data)
    or rag (uploaded document). Uses document presence as the signal."""

    source = "rag" if state.get("uploaded_document") else "postgres"
    return {"selected_source": source}


def route_source(state: Agent_State) -> str:
    """Conditional edge function — returns the next node name."""
    return state["selected_source"]