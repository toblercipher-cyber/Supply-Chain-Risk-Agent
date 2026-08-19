from langchain_core.messages import HumanMessage

from engine.state import Agent_State
from LLM.llm import llm_reasoning

PROMPT = (
    "ROLE: Chief Supply-Chain Risk Officer — Final Assessment\n\n"
    "OBJECTIVE: Produce definitive percentage-based shipment risk assessment "
    "with explicit confidence grading based on evidence quality.\n\n"
    "INPUT:\n"
    "Merged evidence: {evidence}\n"
    "Completeness: {completeness}\n"
    "Weather status: {weather_evidence}\n"
    "Route status: {route_evidence}\n"
    "News status: {news_evidence}\n"
    "Internal status: {internal_evidence}\n\n"
    "INSTRUCTIONS:\n"
    "1. Risk Score (0-100%): Synthesize ALL evidence.\n"
    "   - Base: supplier delay rate, cargo priority, ETA tightness.\n"
    "   - Adjust: severe weather (+), route disruption (+), negative news (+), benign (-).\n"
    "   - Incomplete evidence: uncertainty premium (+10-20%).\n"
    "2. Confidence (MANDATORY):\n"
    "   - HIGH: All 4 sources ok, completeness COMPLETE, quantified risks.\n"
    "   - MEDIUM: 1-2 sources unavailable/error/skipped OR incomplete.\n"
    "   - LOW: 3+ sources unavailable/error/skipped OR critical gaps.\n"
    "   - NEVER HIGH if any API error/unavailable/skipped.\n"
    "   - NEVER treat missing/failed API as benign confirmation.\n"
    "3. Priority: URGENT if risk ≥70% OR high-value cargo + tight ETA (<7 days).\n"
    "4. Reasons: Exactly 3 concise, evidence-backed drivers.\n"
    "5. Action: One specific, executable recommendation.\n\n"
    "LIMITATIONS: API statuses = success/failure, not conditions. "
    "'unavailable' = API can't serve route type (maritime). "
    "'skipped' = no coordinates. Internal = DB/RAG only.\n\n"
    "OUTPUT (exact format):\n\n"
    "Risk: <0-100>%\n"
    "Confidence: <HIGH/MEDIUM/LOW>\n"
    "Priority: <NORMAL/URGENT>\n"
    "Reasons:\n"
    "1. <evidence-backed driver>\n"
    "2. <evidence-backed driver>\n"
    "3. <evidence-backed driver>\n"
    "Action: <specific executable recommendation>"
)


def _assess_evidence_quality(state: Agent_State) -> dict:
    weather = state.get("Weather_Evidence", {})
    route = state.get("Route_Evidence", {})
    news = state.get("News_Evidence", {})
    internal = state.get("DB_Analysis") or state.get("RAG_Analysis") or {}

    def _status(ev: dict) -> str:
        if not ev:
            return "missing"
        if ev.get("status") in ("error", "unavailable", "skipped"):
            return f"{ev.get('status')}: {ev.get('reason', 'unknown')}"
        return "ok"

    return {
        "weather": _status(weather),
        "route": _status(route),
        "news": _status(news),
        "internal": "ok" if internal else "missing",
        "has_errors": any(s.startswith("error") for s in [_status(weather), _status(route), _status(news)]),
        "has_unavailable": any(s.startswith("unavailable") for s in [_status(weather), _status(route), _status(news)]),
        "has_skipped": any(s.startswith("skipped") for s in [_status(weather), _status(route), _status(news)]),
    }


def risk_analysis(state: Agent_State) -> Agent_State:
    evidence = state.get("Evidence_Merger", {})
    sufficient = state.get("evidence_sufficient", True)
    missing = state.get("Feedback", "")

    completeness = "COMPLETE" if sufficient else f"INCOMPLETE — missing: {missing or 'unspecified gaps'}"

    eq = _assess_evidence_quality(state)

    weather_evidence = f"status={eq['weather']}"
    route_evidence = f"status={eq['route']}"
    news_evidence = f"status={eq['news']}"
    internal_evidence = f"status={eq['internal']}"

    prompt = PROMPT.format(
        evidence=evidence,
        completeness=completeness,
        weather_evidence=weather_evidence,
        route_evidence=route_evidence,
        news_evidence=news_evidence,
        internal_evidence=internal_evidence,
    )
    response = llm_reasoning.invoke([HumanMessage(content=prompt)])

    return {"Risk_Analysis": {"report": response.content.strip(), "evidence_complete": sufficient, "evidence_quality": eq}}