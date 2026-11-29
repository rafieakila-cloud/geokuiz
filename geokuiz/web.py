"""API publik gratis: radio, TV resmi, cuaca, dan jam dunia."""

import json
import urllib.parse
import urllib.request
from typing import List

HEADERS = {"User-Agent": "GeoQuizBot/0.1"}
RADIO_API = "https://de1.api.radio-browser.info/json/stations/search"
GEO_API = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_API = "https://api.open-meteo.com/v1/forecast"
TIME_API = "https://www.timeapi.io/api/Time/current/zone?timeZone="

TV_CHANNELS = [
    {"name": "TVRI Nasional", "url": "https://www.tvri.go.id/live"},
    {"name": "TVRI World", "url": "https://www.tvri.go.id/live/2"},
    {"name": "Kompas TV", "url": "https://www.kompastv.co.id/live"},
    {"name": "Metro TV", "url": "https://metro.tv/live"},
    {"name": "CNN Indonesia", "url": "https://www.cnnindonesia.com/tv/live"},
    {"name": "ANTV", "url": "https://www.antvklik.com/live"},
]

TIMEZONES = {
    "jakarta": "Asia/Jakarta", "surabaya": "Asia/Jakarta", "bali": "Asia/Makassar",
    "makassar": "Asia/Makassar", "jayapura": "Asia/Jayapura",
    "singapore": "Asia/Singapore", "kuala lumpur": "Asia/Kuala_Lumpur",
    "bangkok": "Asia/Bangkok", "japan": "Asia/Tokyo", "tokyo": "Asia/Tokyo",
    "seoul": "Asia/Seoul", "beijing": "Asia/Shanghai", "delhi": "Asia/Kolkata",
    "dubai": "Asia/Dubai", "riyadh": "Asia/Riyadh", "cairo": "Africa/Cairo",
    "london": "Europe/London", "paris": "Europe/Paris", "berlin": "Europe/Berlin",
    "new york": "America/New_York", "washington": "America/New_York",
    "chicago": "America/Chicago", "los angeles": "America/Los_Angeles",
    "sao paulo": "America/Sao_Paulo", "sydney": "Australia/Sydney",
}

WEATHER_CODES = {
    0: "Cerah", 1: "Cerah berawan", 2: "Berawan sebagian", 3: "Berawan",
    45: "Berkabut", 48: "Kabut tipis", 51: "Gerimis ringan", 53: "Gerimis",
    55: "Gerimis lebat", 61: "Hujan ringan", 63: "Hujan", 65: "Hujan lebat",
    71: "Salju ringan", 73: "Salju", 75: "Salju lebat", 80: "Hujan sebelah",
    81: "Hujan sebelah lebat", 82: "Hujan deras", 95: "Badai petir",
}


def _get(url):
    request = urllib.request.Request(url, headers=HEADERS)
    with urllib.request.urlopen(request, timeout=12) as response:
        return json.load(response)


def radio(query, limit=5):
    params = {
        "name": query, "limit": str(limit), "hidebroken": "true", "order": "votes", "reverse": "true",
    }
    try:
        data = _get(RADIO_API + "?" + urllib.parse.urlencode(params))
    except Exception:
        return []
    result = []
    for item in data:
        url = item.get("url_resolved") or item.get("url")
        if not url:
            continue
        result.append({
            "name": item.get("name", "-")[:60],
            "country": item.get("country", "-"),
            "tags": (item.get("tags") or "-")[:50],
            "url": url,
        })
    return result


def tv(query=""):
    query = query.strip().lower()
    if not query:
        return TV_CHANNELS
    return [item for item in TV_CHANNELS if query in item["name"].lower()]


def geocode(city):
    params = {"name": city, "count": "1", "language": "id", "format": "json"}
    data = _get(GEO_API + "?" + urllib.parse.urlencode(params))
    results = data.get("results") or []
    return results[0] if results else None


def weather(city):
    place = geocode(city)
    if not place:
        return None
    params = {
        "latitude": place["latitude"], "longitude": place["longitude"],
        "current": "temperature_2m,relative_humidity_2m,wind_speed_10m,weather_code",
        "timezone": "auto",
    }
    data = _get(WEATHER_API + "?" + urllib.parse.urlencode(params))
    current = data.get("current", {})
    code = current.get("weather_code")
    return {
        "city": place.get("name", city),
        "country": place.get("country", "-"),
        "temp": current.get("temperature_2m"),
        "humidity": current.get("relative_humidity_2m"),
        "wind": current.get("wind_speed_10m"),
        "condition": WEATHER_CODES.get(code, f"Kode {code}"),
    }


def clock(city):
    key = city.strip().lower()
    tz = TIMEZONES.get(key)
    if not tz:
        for name, value in TIMEZONES.items():
            if key in name:
                tz = value
                break
    tz = tz or "UTC"
    try:
        data = _get(TIME_API + urllib.parse.quote(tz))
        value = data.get("dateTime") or data.get("datetime") or "-"
        return {"city": city, "timezone": tz, "time": value[:19].replace("T", " ")}
    except Exception:
        return {"city": city, "timezone": tz, "time": "-"}
