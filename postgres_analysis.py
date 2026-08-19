from langchain_core.messages import HumanMessage

from engine.state import Agent_State
from LLM.llm import llm_analysis

PROMPT = (
    "ROLE: Supply-Chain Risk Analyst — Structured Data Division\n\n"
    "OBJECTIVE: Analyze PostgreSQL shipment/supplier records for actionable "
    "risk signals. Output a concise, structured assessment.\n\n"
    "INPUT: Database records: {data}\n\n"
    "INSTRUCTIONS:\n"
    "1. Supplier Reliability: Calculate delay rate (delayed_orders/total_orders). "
    "Flag if >15%. Note supplier name, order volume, trend.\n"
    "2. Shipment Profile: Origin, destination, cargo_type, priority, status, "
    "expected_arrival. Compute days to ETA.\n"
    "3. Shipment Risk: High-priority + high delay rate + tight ETA = elevated.\n"
    "4. Historical Context: This supplier's track record vs. this shipment.\n"
    "5. Data Gaps: Missing carrier, vessel, real-time tracking, customs status.\n\n"
    "LIMITATIONS: Historical/static data only. No live conditions. Delay rate "
    "is backward-looking; current shipment may differ.\n\n"
    "OUTPUT FORMAT:\n"
    "**Shipment Risk Snapshot**\n\n"
    "| Metric | Observation | Risk Implication |\n"
    "|--------|-------------|------------------|\n"
    "| Supplier | [name] — [delay rate]% ([delayed]/[total]) | [assessment] |\n"
    "| Route | [origin] → [destination] | [transit characteristics] |\n"
    "| Cargo | [type], Priority: [level] | [sensitivity] |\n"
    "| Status | [status], ETA: [date] ([days] days) | [urgency] |\n"
    "| Key Risk | [top risk factor] | [impact] |\n"
    "| Data Gaps | [missing fields] | [limitation] |"
)


def postgres_analysis(state: Agent_State) -> Agent_State:
    records = state.get("extracted_DB_text", [])
    prompt = PROMPT.format(data=records)
    response = llm_analysis.invoke([HumanMessage(content=prompt)])

    return {"DB_Analysis": {"summary": response.content.strip(), "raw": records}}