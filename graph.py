from langgraph.graph import StateGraph, END

from engine.state import Agent_State

from Nodes.input_validation import input_validation
from Nodes.query_optimizer import query_optimizer
from Nodes.document_classifier import document_classifier
from Nodes.source_router import source_router, route_source
from Nodes.postgres_retriever import postgres_retriever
from Nodes.postgres_analysis import postgres_analysis
from Nodes.rag_retriever import rag_retriever
from Nodes.rag_analysis import rag_analysis
from Nodes.coordinate_extraction import coordinate_extraction
from Nodes.weather_node import weather_node
from Nodes.route_node import route_node
from Nodes.news_node import news_node
from Nodes.evidence_merger import evidence_merger
from Nodes.evidence_evaluator import evidence_evaluator
from Nodes.targeted_retrieval import targeted_retrieval
from Nodes.risk_analysis import risk_analysis
from Nodes.human_review import human_review_doc, human_review_final
from Nodes.feedback import feedback
from Nodes.simple_processing import simple_processing
from Nodes.parallel_analysis import parallel_analysis
from Nodes.report_generator import report_generator


# ---- Conditional routing functions ----

def classifier_condition(state: Agent_State) -> str:
    return "relevant" if state.get("document_relevant") else "irrelevant"


def doc_proceed_condition(state: Agent_State) -> str:
    return "approve" if state.get("document_review_approved") else "reject"


def evidence_condition(state: Agent_State) -> str:
    MAX_RETRIES = 3
    if state.get("retry_count", 0) >= MAX_RETRIES:
        return "enough"
    return "enough" if state.get("evidence_sufficient") else "not_enough"


def final_review_condition(state: Agent_State) -> str:
    return "approve" if state.get("final_review_approved") else "reject"


def targeted_retrieval_route(state: Agent_State) -> str:
    """Route targeted retrieval back to the correct analysis node."""
    return "postgres_analysis" if state.get("selected_source") == "postgres" else "rag_analysis"


# ---- Build graph ----

builder = StateGraph(Agent_State)

builder.add_node("input_validation", input_validation)
builder.add_node("query_optimizer", query_optimizer)
builder.add_node("document_classifier", document_classifier)

builder.add_node("source_router", source_router)
builder.add_node("postgres_retriever", postgres_retriever)
builder.add_node("postgres_analysis", postgres_analysis)
builder.add_node("rag_retriever", rag_retriever)
builder.add_node("rag_analysis", rag_analysis)
builder.add_node("coordinate_extraction", coordinate_extraction)

builder.add_node("weather_node", weather_node)
builder.add_node("route_node", route_node)
builder.add_node("news_node", news_node)

builder.add_node("evidence_merger", evidence_merger)
builder.add_node("evidence_evaluator", evidence_evaluator)
builder.add_node("query_optimizer_retry", query_optimizer)
builder.add_node("targeted_retrieval", targeted_retrieval)

builder.add_node("risk_analysis", risk_analysis)
builder.add_node("human_review_doc", human_review_doc)
builder.add_node("human_review_final", human_review_final)
builder.add_node("feedback", feedback)

builder.add_node("simple_processing", simple_processing)
builder.add_node("parallel_analysis", parallel_analysis)
builder.add_node("report_generator", report_generator)

# ---- Sequential entry ----
builder.set_entry_point("input_validation")
builder.add_edge("input_validation", "query_optimizer")
builder.add_edge("query_optimizer", "document_classifier")

# ---- Document Classifier branch ----
builder.add_conditional_edges(
    "document_classifier",
    classifier_condition,
    {"relevant": "source_router", "irrelevant": "human_review_doc"},
)
builder.add_conditional_edges(
    "human_review_doc",
    doc_proceed_condition,
    {"approve": "simple_processing", "reject": END},
)
builder.add_edge("simple_processing", "parallel_analysis")
builder.add_edge("parallel_analysis", END)

# ---- Conditional Source Router ----
builder.add_conditional_edges(
    "source_router",
    route_source,
    {"postgres": "postgres_retriever", "rag": "rag_retriever"},
)
builder.add_edge("postgres_retriever", "postgres_analysis")
builder.add_edge("rag_retriever", "rag_analysis")

# ---- Coordinate Extraction (from DB/RAG analysis) ----
builder.add_edge("postgres_analysis", "coordinate_extraction")
builder.add_edge("rag_analysis", "coordinate_extraction")

# ---- Parallel Live Investigation (fan-out from coordinate extraction) ----
builder.add_edge("coordinate_extraction", "weather_node")
builder.add_edge("coordinate_extraction", "route_node")
builder.add_edge("coordinate_extraction", "news_node")

# ---- Join into Evidence Merger ----
for node in ("weather_node", "route_node", "news_node"):
    builder.add_edge(node, "evidence_merger")

builder.add_edge("evidence_merger", "evidence_evaluator")

# ---- Iterative Workflow ----
builder.add_conditional_edges(
    "evidence_evaluator",
    evidence_condition,
    {"enough": "risk_analysis", "not_enough": "query_optimizer_retry"},
)
builder.add_edge("query_optimizer_retry", "targeted_retrieval")
builder.add_conditional_edges(
    "targeted_retrieval",
    targeted_retrieval_route,
    {"postgres_analysis": "postgres_analysis", "rag_analysis": "rag_analysis"},
)

# ---- Human-in-the-Loop (final report) ----
builder.add_edge("risk_analysis", "human_review_final")
builder.add_conditional_edges(
    "human_review_final",
    final_review_condition,
    {"approve": "report_generator", "reject": "feedback"},
)
builder.add_edge("feedback", "risk_analysis")
builder.add_edge("report_generator", END)

graph = builder.compile()
app = graph  # CLAUDE CHANGE: Expose 'app' import name for main.py compatibility