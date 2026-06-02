import os
import json
import requests
from mcp.server.fastmcp import FastMCP

app = FastMCP("weather-server")


@app.tool()
def get_weather(city: str) -> str:
    """Get current weather and short-term forecast for a city.

    Parameters:
    city (str): the city name
    """
    api_key = os.environ.get("WEATHER_API_KEY")
    if not api_key:
        return json.dumps({"error": "WEATHER_API_KEY environment variable not set"})

    try:
        params = {"q": city, "appid": api_key, "units": "metric"}

        current_resp = requests.get(
            "https://api.openweathermap.org/data/2.5/weather",
            params=params, timeout=10,
        )
        current_resp.raise_for_status()
        current = current_resp.json()

        forecast_resp = requests.get(
            "https://api.openweathermap.org/data/2.5/forecast",
            params=params, timeout=10,
        )
        forecast_resp.raise_for_status()
        forecast = forecast_resp.json()

        result = {
            "city": city,
            "current": {
                "temp_c": current["main"]["temp"],
                "feels_like_c": current["main"]["feels_like"],
                "humidity_pct": current["main"]["humidity"],
                "description": current["weather"][0]["description"],
                "wind_speed_ms": current["wind"]["speed"],
            },
            "forecast_24h": [
                {
                    "datetime": item["dt_txt"],
                    "temp_c": item["main"]["temp"],
                    "description": item["weather"][0]["description"],
                }
                for item in forecast["list"][:8]
            ],
        }
        return json.dumps(result, indent=2)
    except requests.RequestException as e:
        return json.dumps({"error": f"Weather API request failed: {str(e)}"})
    except Exception as e:
        return json.dumps({"error": str(e)})


if __name__ == "__main__":
    app.run(transport="stdio")
