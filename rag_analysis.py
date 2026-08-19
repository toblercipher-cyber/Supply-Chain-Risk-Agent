from langchain_core.messages import HumanMessage

from engine.state import Agent_State
from LLM.llm import llm_analysis

PROMPT = (
    "ROLE: Supply-Chain Risk Analyst — Document Intelligence\n\n"
    "OBJECTIVE: Analyze document excerpts for shipment risk signals relevant "
    "to the query. Synthesize into a structured assessment.\n\n"
    "INPUT:\n"
    "Query: {q}\n"
    "Excerpts: {chunks}\n\n"
    "INSTRUCTIONS:\n"
    "1. Extract Entities: Shipments, suppliers, origins, destinations, cargo, "
    "carriers, vessels, ports, dates, quantities.\n"
    "2. Risk Signals: Delays, disruptions, quality issues, compliance violations, "
    "force majeure, geopolitical risk, weather impact, capacity constraints.\n"
    "3. Timeline: Expected vs. actual dates, lead times, buffers.\n"
    "4. Credibility: Contracts > emails > notes > hearsay.\n"
    "5. Gaps: What documents do NOT cover (no real-time tracking, no carrier "
    "metrics, no customs status, no weather en-route).\n\n"
    "LIMITATIONS: Static excerpts only. Real-time conditions may have changed. "
    "May contain unverified claims; note uncertainty.\n\n"
    "OUTPUT FORMAT:\n"
    "**Document Risk Assessment**\n\n"
    "| Finding | Evidence Source | Risk Level | Notes |\n"
    "|---------|----------------|------------|-------|\n"
    "| [specific risk signal] | [doc section/quote] | [HIGH/MEDIUM/LOW] | [context] |\n"
    "| [data gap] | N/A | — | [what is missing] |"
)


def rag_analysis(state: Agent_State) -> Agent_State:
    chunks = state.get("extracted_RAG_text", [])
    prompt = PROMPT.format(q=state["user_Query"], chunks=chunks)
    response = llm_analysis.invoke([HumanMessage(content=prompt)])

    return {"RAG_Analysis": {"summary": response.content.strip(), "raw": chunks}}