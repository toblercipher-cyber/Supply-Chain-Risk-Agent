from langchain_core.messages import HumanMessage

from engine.state import Agent_State
from LLM.llm import llm_fast

PROMPT = (
    "ROLE: Supply-Chain Document Relevance Analyst\n\n"
    "OBJECTIVE: Determine if the document excerpt contains information relevant "
    "to a shipment risk investigation (supplier, shipment, route, delay, disruption).\n\n"
    "INPUT:\n"
    "Investigation query: {q}\n"
    "Document excerpt (first 1000 chars): {doc}\n\n"
    "INSTRUCTIONS:\n"
    "Relevant if document discusses ANY of:\n"
    "- Specific shipment/supplier/carrier/vessel names matching query\n"
    "- Origin, destination, port, route, lane, transit time\n"
    "- Delays, disruptions, ETA changes, demurrage, detention\n"
    "- Cargo details: type, value, priority, temperature control\n"
    "- Customs, compliance, documentation, sanctions\n"
    "- Weather impact, force majeure, geopolitical disruption\n"
    "- Carrier performance, capacity, schedule reliability\n\n"
    "NOT relevant: generic financial reports, HR policies, marketing materials, "
    "unrelated technical manuals, company names without logistics context.\n\n"
    "OUTPUT: Only YES or NO"
)


def document_classifier(state: Agent_State) -> Agent_State:
    doc_path = state.get("uploaded_document")
    if not doc_path:
        return {"document_relevant": True}

    with open(doc_path, "r", errors="ignore") as f:
        excerpt = f.read(1000)

    prompt = PROMPT.format(q=state["user_Query"], doc=excerpt)
    response = llm_fast.invoke([HumanMessage(content=prompt)])
    relevant = "YES" in response.content.strip().upper()

    return {"document_relevant": relevant}