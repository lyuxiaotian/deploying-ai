import re
import requests

GEOCODE_URL = "https://geocoding-api.open-meteo.com/v1/search"
FORECAST_URL = "https://api.open-meteo.com/v1/forecast"


def _extract_location(text: str) -> str:
    """Extract city name from common weather query patterns."""
    t = text.strip()

    # Pattern 1: "weather in Toronto"
    m = re.search(r"\bweather\s+in\s+([A-Za-z\s\-']+)", t, flags=re.IGNORECASE)
    if m:
        return m.group(1).strip()

    # Pattern 2: "Toronto weather"
    m = re.search(r"([A-Za-z\s\-']+)\s+weather", t, flags=re.IGNORECASE)
    if m:
        return m.group(1).strip()

    # Pattern 3: first word fallback (e.g., "Vancouver forecast tomorrow")
    first_word = t.split()[0]
    if first_word.isalpha():
        return first_word

    return "Toronto"


def _geocode(city: str):
    """Convert city name to latitude/longitude."""
    r = requests.get(
        GEOCODE_URL,
        params={"name": city, "count": 1, "language": "en", "format": "json"},
        timeout=15,
    )
    r.raise_for_status()

    data = r.json()
    results = data.get("results") or []

    if not results:
        return None

    x = results[0]
    return {
        "name": x.get("name"),
        "country": x.get("country"),
        "lat": x.get("latitude"),
        "lon": x.get("longitude"),
        "tz": x.get("timezone"),
    }


def _forecast(lat: float, lon: float, tz: str | None):
    """Fetch forecast from Open-Meteo."""
    r = requests.get(
        FORECAST_URL,
        params={
            "latitude": lat,
            "longitude": lon,
            "timezone": tz or "America/Toronto",
            "daily": [
                "temperature_2m_max",
                "temperature_2m_min",
                "precipitation_probability_max",
                "wind_speed_10m_max",
            ],
        },
        timeout=15,
    )
    r.raise_for_status()
    return r.json()


def get_weather_summary(user_message: str) -> str:
    """Return a rewritten natural-language weather summary."""
    city = _extract_location(user_message)
    geo = _geocode(city)

    if not geo:
        return f"I couldn't find the location '{city}'. Try using an English city name."

    fx = _forecast(geo["lat"], geo["lon"], geo.get("tz"))
    daily = fx.get("daily") or {}

    dates = daily.get("time") or []
    tmax = daily.get("temperature_2m_max") or []
    tmin = daily.get("temperature_2m_min") or []
    pop = daily.get("precipitation_probability_max") or []
    wind = daily.get("wind_speed_10m_max") or []

    if not dates:
        return "Weather API returned incomplete data. Please try again later."

    lines = []
    n = min(3, len(dates))

    for i in range(n):
        lines.append(
            f"{dates[i]}: {tmin[i]}–{tmax[i]}°C, "
            f"precipitation probability up to {pop[i]}%, "
            f"max wind speed {wind[i]} km/h"
        )

    suggestion = (
        "Suggestion: bring an umbrella if precipitation probability exceeds 50%, "
        "and dress based on the minimum temperature in the morning/evening."
    )

    return (
        f"Location: {geo['name']}, {geo['country']} (Timezone: {geo.get('tz','')})\n\n"
        "3-Day Weather Overview:\n"
        + "\n".join(lines)
        + "\n\n"
        + suggestion
    )