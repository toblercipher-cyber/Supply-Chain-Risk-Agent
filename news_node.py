import os
import requests

from engine.state import Agent_State

NEWS_URL = "https://newsapi.org/v2/everything"
NEWS_API_KEY = os.getenv("NEWS_API_KEY")


def news_node(state: Agent_State) -> Agent_State:
    """Fetches recent news that may affect the shipment route/region,
    targeted at origin/destination ports rather than the raw free-text query."""

    db_data = state.get("DB_Analysis", {}).get("raw", [{}])
    record = db_data[0] if db_data else {}
    origin = record.get("origin") or state.get("origin", "")
    destination = record.get("destination") or state.get("destination", "")

    search_terms = " OR ".join(t for t in [origin, destination] if t)
    if not search_terms:
        return {"News_Evidence": {"status": "skipped", "reason": "no origin/destination"}}

    params = {
        "q": f"({search_terms}) AND (port OR shipping OR logistics OR customs OR disruption)",
        "sortBy": "publishedAt",
        "pageSize": 5,
        "language": "en",
        "apiKey": NEWS_API_KEY,
    }

    resp = requests.get(NEWS_URL, params=params, timeout=10)
    resp.raise_for_status()
    articles = resp.json().get("articles", [])

    return {
        "News_Evidence": {
            "source": "newsapi",
            "headlines": [a["title"] for a in articles],
        }
    }