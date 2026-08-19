import os
import requests

from engine.state import Agent_State

GRAPHHOPPER_URL = "https://graphhopper.com/api/1/route"
GRAPHHOPPER_API_KEY = os.getenv("GRAPHHOPPER_API_KEY")


def route_node(state: Agent_State) -> Agent_State:
    """Fetches route distance/time between origin and destination.
    Gracefully degrades for international/maritime routes that a
    car-routing API cannot compute."""

    origin = state.get("origin_coords")      # [lat, lon]
    dest = state.get("dest_coords")
    if not origin or not dest:
        return {"Route_Evidence": {"status": "skipped", "reason": "no coordinates"}}

    params = {
        "point": [f"{origin[0]},{origin[1]}", f"{dest[0]},{dest[1]}"],
        "vehicle": "car",
        "key": GRAPHHOPPER_API_KEY,
    }

    try:
        resp = requests.get(GRAPHHOPPER_URL, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        path = data.get("paths", [{}])[0]

        return {
            "Route_Evidence": {
                "source": "graphhopper",
                "distance_m": path.get("distance"),
                "time_ms": path.get("time"),
            }
        }
    except requests.exceptions.HTTPError:
        return {
            "Route_Evidence": {
                "status": "unavailable",
                "reason": "international/maritime route — no land-routing data available",
            }
        }