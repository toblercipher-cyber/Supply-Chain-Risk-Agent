from langchain_core.messages import HumanMessage

from engine.state import Agent_State
from LLM.llm import llm_fast

MAX_RETRIES = 3

PROMPT = (
    "ROLE: Supply-Chain Evidence Quality Auditor\n\n"
    "OBJECTIVE: Determine if merged evidence is sufficient for a credible "
    "shipment risk assessment. Be rigorous.\n\n"
    "INPUT: Merged investigation summary: {evidence}\n\n"
    "EVALUATION CRITERIA (ALL must be met for YES):\n"
    "1. Shipment Identity: Supplier, origin, destination, cargo, priority, ETA — all present.\n"
    "2. Supplier Risk: Delay rate, order volume, historical performance — quantified.\n"
    "3. Route Risk: Transit time, lane, congestion, customs, chokepoints — assessed.\n"
    "4. Weather Disruption: Current conditions + forecast at origin/destination/en-route.\n"
    "5. News/Geopolitical: Relevant disruptions, strikes, sanctions, port ops.\n"
    "6. Data Quality: No critical API failures (error/unavailable) without documented gaps.\n"
    "7. Quantification: Risks have measurable impact (days, %, $) not just qualitative.\n\n"
    "INSTRUCTIONS:\n"
    "1. Check each criterion against evidence.\n"
    "2. Identify SPECIFIC missing elements.\n"
    "3. If APIs error/unavailable, note which and why it matters.\n"
    "4. If internal data missing (no DB records, no doc chunks), flag it.\n\n"
    "LIMITATIONS: Evidence = internal + live APIs. Some APIs unavailable. "
    "News often irrelevant. Route API = land only. Iterative — gaps may be targeted next round.\n\n"
    "OUTPUT:\n"
    "Line 1: YES or NO\n"
    "If NO, line 2: Specific missing items (comma-separated, actionable).\n"
    "Example NO:\n"
    "NO\n"
    "Carrier on-time performance, real-time vessel AIS position, customs clearance status, quantitative cost-of-delay estimate"
)


def evidence_evaluator(state: Agent_State) -> Agent_State:
    retry_count = state.get("retry_count", 0)
    if retry_count >= MAX_RETRIES:
        return {"evidence_sufficient": True, "Feedback": ""}

    evidence = state.get("Evidence_Merger", {})
    prompt = PROMPT.format(evidence=evidence)
    response = llm_fast.invoke([HumanMessage(content=prompt)]).content.strip()

    lines = response.split("\n", 1)
    sufficient = lines[0].strip().upper().startswith("YES")
    missing = lines[1].strip() if len(lines) > 1 and not sufficient else ""

    return {"evidence_sufficient": sufficient, "Feedback": missing}