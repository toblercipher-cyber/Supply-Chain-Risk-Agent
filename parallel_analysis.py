from langchain_core.messages import HumanMessage

from engine.state import Agent_State
from LLM.llm import llm_fast

PROMPT = (
    "ROLE: Supply-Chain Analyst — Standalone Document Summary\n\n"
    "OBJECTIVE: Produce a concise 3-line risk/route/context summary from "
    "document text for the 'irrelevant document approved' path.\n\n"
    "INPUT: Document text: {text}\n\n"
    "INSTRUCTIONS:\n"
    "1. Risk: Primary supply-chain risk signal (delay, disruption, quality, "
    "compliance, capacity, weather, geopolitical) or 'none identified'.\n"
    "2. Route: Shipment lane if present (origin → destination, mode, transit, "
    "carrier) or 'route not specified'.\n"
    "3. Context: Cargo type, supplier, priority, timeline, or 'insufficient context'.\n\n"
    "LIMITATIONS: Document was irrelevant to query. Standalone — no live APIs, "
    "no DB, no cross-referencing.\n\n"
    "OUTPUT (exactly 3 lines):\n"
    "Risk: <primary risk or 'none identified'>\n"
    "Route: <lane details or 'route not specified'>\n"
    "Context: <key context or 'insufficient context'>"
)


def parallel_analysis(state: Agent_State) -> Agent_State:
    text = state.get("extracted_RAG_text", [])
    prompt = PROMPT.format(text=text)
    response = llm_fast.invoke([HumanMessage(content=prompt)])

    return {"Simple_Analysis": {"summary": response.content.strip()}}