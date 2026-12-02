"""
Weather Model
Fetches the current weather for a city from WeatherAPI.
"""

import requests

from config import settings

API_URL = "https://api.weatherapi.com/v1/current.json"


def get_weather(city="Tel Aviv"):
    """
    Returns a dict {temp, description, city, icon_url}, or None if the weather is unavailable.
    """
    params = {"key": settings.WEATHER_API_KEY, "q": city, "lang": "en"}
    try:
        r = requests.get(API_URL, params=params, timeout=10)
        if r.status_code != 200:
            return None
        data = r.json()
        return {
            "temp": data["current"]["temp_c"],
            "description": data["current"]["condition"]["text"],
            "city": data["location"]["name"],
            "icon_url": f"https:{data['current']['condition']['icon']}",
        }
    except Exception:
        return None
