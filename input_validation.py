from engine.state import Agent_State

ALLOWED_EXTENSIONS = {".pdf", ".csv", ".json", ".txt"}
class InputValidationError(Exception):
    pass

def input_validation(state: Agent_State) -> Agent_State:
    """Validates user query and, if present, the uploaded document."""
    query = (state.get("user_Query") or "").strip()
    if not query:
        raise InputValidationError("user_Query is empty.")
    doc_path = state.get("uploaded_document")
    if doc_path:
        ext = "." + doc_path.rsplit(".", 1)[-1].lower() if "." in doc_path else ""
        if ext not in ALLOWED_EXTENSIONS:
            raise InputValidationError(f"Unsupported document type: {ext}")
    return {
        "user_Query": query,
        "original_query": query,
        "uploaded_document": doc_path,
        "retry_count": 0,
    }