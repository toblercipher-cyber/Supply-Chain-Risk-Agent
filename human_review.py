from langgraph.types import interrupt

from engine.state import Agent_State


def human_review_doc(state: Agent_State) -> Agent_State:
    """Pauses the graph for human approval to proceed with an irrelevant document."""

    decision = interrupt(
        {
            "question": "Document appears irrelevant. Proceed anyway?",
            "document_relevant": state.get("document_relevant"),
        }
    )

    return {"document_review_approved": decision == "approve"}


def human_review_final(state: Agent_State) -> Agent_State:
    """Pauses the graph for human approval of the risk report before it's finalized."""

    decision = interrupt(
        {
            "question": "Approve this risk report?",
            "risk_analysis": state.get("Risk_Analysis"),
        }
    )

    return {"final_review_approved": decision == "approve"}