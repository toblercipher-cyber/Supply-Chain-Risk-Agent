from langchain_core.messages import HumanMessage

from engine.state import Agent_State
from LLM.llm import llm_analysis

PROMPT = (
    "ROLE: Lead Supply-Chain Risk Investigator — Evidence Synthesis\n\n"
    "OBJECTIVE: Merge internal analysis (DB/RAG) with live evidence (weather, "
    "route, news) into a coherent investigation summary for Risk Analysis.\n\n"
    "INPUT:\n"
    "Internal Analysis: {internal}\n"
    "Weather Evidence: {weather}\n"
    "Route Evidence: {route}\n"
    "News Evidence: {news}\n\n"
    "INSTRUCTIONS:\n"
    "1. Core Shipment Facts: Supplier, origin→destination, cargo, priority, "
    "status, ETA, delay history from internal analysis.\n"
    "2. Live Evidence Status: For each (weather/route/news), state: data received, "
    "key finding, quality (ok/error/unavailable/missing).\n"
    "3. Cross-Cutting Signals: Corroborating/conflicting signals across sources "
    "(e.g., storm + route disruption + port closure news).\n"
    "4. Evidence Gaps: Missing/failed APIs and confidence impact.\n\n"
    "LIMITATIONS: Internal = historical/static. Live APIs = current only. "
    "News may be irrelevant. Route API (GraphHopper) = land only; maritime = unavailable.\n\n"
    "OUTPUT FORMAT:\n"
    "**Supply-Chain Risk Investigation Summary**\n\n"
    "### 1. Core Shipment Facts (Internal)\n"
    "| Attribute | Detail | Source |\n"
    "|-----------|--------|--------|\n"
    "| [key facts] | [values] | DB/RAG |\n\n"
    "### 2. Live Evidence Status\n"
    "| Source | Status | Key Finding |\n"
    "|--------|--------|-------------|\n"
    "| Weather | [ok/error/unavailable/missing] | [condition or gap] |\n"
    "| Route | [ok/error/unavailable/missing] | [distance/ETA or gap] |\n"
    "| News | [ok/error/unavailable/missing] | [relevant headlines or gap] |\n\n"
    "### 3. Cross-Cutting Risk Signals\n"
    "- [Signal]: [evidence from multiple sources]\n\n"
    "### 4. Evidence Gaps & Confidence Impact\n"
    "- [Gap]: [impact on assessment]"
)


def evidence_merger(state: Agent_State) -> Agent_State:
    internal = state.get("DB_Analysis") or state.get("RAG_Analysis") or {}

    prompt = PROMPT.format(
        internal=internal,
        weather=state.get("Weather_Evidence", {}),
        route=state.get("Route_Evidence", {}),
        news=state.get("News_Evidence", {}),
    )
    response = llm_analysis.invoke([HumanMessage(content=prompt)])

    return {"Evidence_Merger": {"summary": response.content.strip()}}