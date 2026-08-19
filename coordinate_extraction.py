import re
import requests
from langchain_core.messages import HumanMessage

from engine.state import Agent_State
from LLM.llm import llm_fast


NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"

LOCATION_EXTRACT_PROMPT = (
    "ROLE: Geospatial Analyst — Supply-Chain Division\n\n"
    "OBJECTIVE: Extract precise origin/destination for geocoding and downstream "
    "weather/route/news API calls.\n\n"
    "INPUT: Text: {text}\n\n"
    "INSTRUCTIONS:\n"
    "1. Identify origin (shipping from, departing, loaded at, port of loading) "
    "and destination (shipping to, arriving at, delivered to, port of discharge).\n"
    "2. Use city, state/province, country format. Prefer port names for maritime "
    "(e.g., \"Port of Shanghai, China\").\n"
    "3. If one location found, use for both. If none, return \"none\" for both.\n\n"
    "LIMITATIONS: Text may contain multiple locations; select primary shipment lane. "
    "Ambiguous references = none.\n\n"
    "OUTPUT (exact format):\n"
    "ORIGIN: <city, country> | DESTINATION: <city, country>\n\n"
    "Examples:\n"
    "ORIGIN: Shanghai, China | DESTINATION: Los Angeles, USA\n"
    "ORIGIN: Port of Rotterdam, Netherlands | DESTINATION: Port of Singapore, Singapore\n"
    "ORIGIN: none | DESTINATION: none"
)


def coordinate_extraction(state: Agent_State) -> Agent_State:
    """Extracts latitude/longitude from origin/destination strings in DB or RAG analysis."""

    internal = state.get("DB_Analysis") or state.get("RAG_Analysis") or {}
    raw = internal.get("raw", [])

    origin_str = None
    dest_str = None

    if raw and isinstance(raw, list) and len(raw) > 0:
        first = raw[0]
        if isinstance(first, dict):
            # DB records: structured dict with origin/destination
            origin_str = first.get("origin")
            dest_str = first.get("destination")
        elif isinstance(first, str):
            # RAG chunks: text string - use LLM to extract locations
            text = " ".join(raw[:3])  # use first 3 chunks
            try:
                response = llm_fast.invoke([HumanMessage(content=LOCATION_EXTRACT_PROMPT.format(text=text))])
                content = response.content.strip()
                # Parse: ORIGIN: <loc> | DESTINATION: <loc>
                for part in content.split("|"):
                    part = part.strip()
                    if part.upper().startswith("ORIGIN:"):
                        val = part.split(":", 1)[1].strip()
                        origin_str = val if val.lower() != "none" else None
                    elif part.upper().startswith("DESTINATION:"):
                        val = part.split(":", 1)[1].strip()
                        dest_str = val if val.lower() != "none" else None
            except Exception:
                # Fallback: regex for common patterns
                text_lower = text.lower()
                from_match = re.search(r'from\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)', text)
                to_match = re.search(r'to\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)', text)
                if from_match:
                    origin_str = from_match.group(1)
                if to_match:
                    dest_str = to_match.group(1)

    def geocode(location: str):
        if not location:
            return None
        try:
            params = {"q": location, "format": "json", "limit": 1}
            headers = {"User-Agent": "SupplyChainRiskAgent/1.0"}
            resp = requests.get(NOMINATIM_URL, params=params, headers=headers, timeout=10)
            resp.raise_for_status()
            results = resp.json()
            if results:
                return float(results[0]["lat"]), float(results[0]["lon"])
        except Exception:
            pass
        return None

    origin_coords = geocode(origin_str) if origin_str else None
    dest_coords = geocode(dest_str) if dest_str else None

    # Default to origin for weather if no destination
    lat = origin_coords[0] if origin_coords else None
    lon = origin_coords[1] if origin_coords else None

    return {
        "latitude": lat,
        "longitude": lon,
        "origin_coords": list(origin_coords) if origin_coords else None,
        "dest_coords": list(dest_coords) if dest_coords else None,
        "origin": origin_str,
        "destination": dest_str,
    }