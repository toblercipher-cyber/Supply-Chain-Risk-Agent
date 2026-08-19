from engine.state import Agent_State


def feedback(state: Agent_State) -> Agent_State:
    """Records human rejection feedback on the risk report and loops
    back to Risk Analysis for regeneration."""

    return {"retry_count": state.get("retry_count", 0) + 1}