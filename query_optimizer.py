from langchain_core.messages import HumanMessage

from engine.state import Agent_State
from LLM.llm import llm_fast

PROMPT = (
    "ROLE: Supply-Chain Intelligence Analyst\n\n"
    "OBJECTIVE: Transform the investigation query into a precise, retrieval-optimized "
    "search query targeting ALL evidence categories for a shipment risk assessment.\n\n"
    "INPUT:\n"
    "Original query: {q}\n"
    "Missing evidence feedback: {missing}\n\n"
    "INSTRUCTIONS:\n"
    "1. Extract core entities: shipment ID, supplier name, origin, destination, cargo.\n"
    "2. Build targeted keywords for each risk category:\n"
    "   - Supplier reliability: delay history, on-time performance, financial health\n"
    "   - Shipment risk: cargo type, priority, ETA, status, value\n"
    "   - Route risk: lane, transit time, port congestion, customs, chokepoints\n"
    "   - Weather disruption: current conditions, forecast, severe alerts at origin/destination/en-route\n"
    "   - News/geopolitical: strikes, regulations, accidents, sanctions, port operations\n"
    "3. If missing evidence provided, prioritize those gaps explicitly.\n"
    "4. Use Boolean operators (AND/OR), quotes for exact phrases.\n"
    "5. Max 500 characters.\n\n"
    "OUTPUT: Only the rewritten query string. No explanation."
)


def query_optimizer(state: Agent_State) -> Agent_State:
    raw_query = state.get("original_query") or state["user_Query"]
    missing_evidence = state.get("Feedback")

    missing_str = missing_evidence if missing_evidence else "None"
    prompt = PROMPT.format(q=raw_query, missing=missing_str)

    response = llm_fast.invoke([HumanMessage(content=prompt)])
    optimized_query = response.content.strip()

    return {
        "user_Query": optimized_query,
        "retry_count": state.get("retry_count", 0) + (1 if missing_evidence else 0),
    }