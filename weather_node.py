import os
import requests

from engine.state import Agent_State

OPENWEATHER_URL = "https://api.openweathermap.org/data/2.5/weather"
OPENWEATHER_API_KEY = os.getenv("OPENWEATHER_API_KEY")


def weather_node(state: Agent_State) -> Agent_State:
    """Fetches current weather conditions for the shipment route."""

    lat = state.get("latitude")
    lon = state.get("longitude")
    if lat is None or lon is None:
        return {"Weather_Evidence": {"status": "skipped", "reason": "no coordinates"}}

    try:
        params = {"lat": lat, "lon": lon, "appid": OPENWEATHER_API_KEY, "units": "metric"}
        resp = requests.get(OPENWEATHER_URL, params=params, timeout=10)
        resp.raise_for_status()
        data = resp.json()

        return {
            "Weather_Evidence": {
                "source": "openweather",
                "condition": data.get("weather", [{}])[0].get("description"),
                "temp_c": data.get("main", {}).get("temp"),
                "wind_speed": data.get("wind", {}).get("speed"),
            }
        }
    except Exception as e:
        return {"Weather_Evidence": {"status": "error", "reason": str(e)}}