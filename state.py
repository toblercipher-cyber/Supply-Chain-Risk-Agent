from langchain_core.messages import BaseMessage
from langgraph.graph.message import add_messages
from typing import Annotated, TypedDict, Literal, Optional


class Agent_State(TypedDict):

    #---User Input---#
    messages: Annotated[list[BaseMessage], add_messages]
    user_Query: str
    uploaded_document: Optional[str]
    original_query: str          # preserve raw query for DB retrieval
    shipment_id: Optional[str]   # explicit shipment ID if parsed

    #---Document Classifier---#
    document_relevant: bool
    document_review_approved: bool      # human decision: proceed with irrelevant doc?

    #---Conditional Source Router---#
    selected_source: Literal["postgres", "rag"]

    #---PostgreSQL Branch---#
    extracted_DB_text: list
    DB_Analysis: dict

    #---Document RAG Branch---#
    extracted_RAG_text: list
    RAG_Analysis: dict

    #---Simple Independent Path (irrelevant doc, approved)---#
    Simple_Analysis: dict

    #---Coordinates for Live APIs (extracted from DB/RAG)---#
    latitude: Optional[float]
    longitude: Optional[float]
    origin_coords: Optional[list]      # [lat, lon]
    dest_coords: Optional[list]        # [lat, lon]
    origin: Optional[str]
    destination: Optional[str]

    #---Parallel Live Investigation (3 separate keys, no reducer needed)---#
    Weather_Evidence: dict
    Route_Evidence: dict
    News_Evidence: dict

    #---Evidence Merger & Evaluation (separate node reads the 3 above)---#
    Evidence_Merger: dict
    evidence_sufficient: bool
    retry_count: int

    #---Risk Analysis---#
    Risk_Analysis: dict

    #---Human Review (final report)---#
    final_review_approved: bool
    Feedback: str

    #---Final Output---#
    Final_Report: str
    Audio_URL: str