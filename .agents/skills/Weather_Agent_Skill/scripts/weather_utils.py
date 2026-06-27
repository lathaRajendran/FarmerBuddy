import json
import random
import urllib.request

# Coordinates for major agricultural centers in India
INDIAN_LOCATIONS = {
    "delhi": (28.61, 77.20),
    "mumbai": (19.07, 72.87),
    "pune": (18.52, 73.85),
    "nashik": (19.99, 73.78),
    "nagpur": (21.14, 79.08),
    "ludhiana": (30.90, 75.85),
    "amritsar": (31.63, 74.87),
    "hyderabad": (17.38, 78.48),
    "bengaluru": (12.97, 77.59),
    "bangalore": (12.97, 77.59),
    "chennai": (13.08, 80.27),
    "coimbatore": (11.01, 76.95),
    "patna": (25.59, 85.13),
    "jaipur": (26.91, 75.78),
    "guntur": (16.30, 80.43),
    "vijayawada": (16.50, 80.64),
    "raipur": (21.25, 81.62),
    "bhopal": (23.25, 77.41),
    "indore": (22.71, 75.85),
    "lucknow": (26.84, 80.94),
    "kanpur": (26.44, 80.33),
    "surat": (21.17, 72.83),
    "ahmedabad": (23.02, 72.57),
    "guwahati": (26.14, 91.73),
    "ranchi": (23.34, 85.30),
    "bhubaneswar": (20.27, 85.84),
    "kolar": (13.13, 78.13),
    "agra": (27.17, 78.00),
}

WMO_WEATHER_CODES = {
    0: "Clear Sky",
    1: "Mainly Clear",
    2: "Partly Cloudy",
    3: "Overcast",
    45: "Foggy",
    48: "Depositing Frost Fog",
    51: "Light Drizzle",
    53: "Moderate Drizzle",
    55: "Dense Drizzle",
    61: "Slight Rain",
    63: "Moderate Rain",
    65: "Heavy Rain",
    80: "Slight Rain Showers",
    81: "Moderate Rain Showers",
    82: "Violent Rain Showers",
    95: "Thunderstorm",
    96: "Thunderstorm with Slight Hail",
    99: "Thunderstorm with Heavy Hail",
}


def fetch_weather(location: str) -> dict:
    """Fetches real-time weather details from Open-Meteo API for Indian locations."""
    loc_lower = location.lower().strip()
    lat, lon = 20.5937, 78.9629  # Default center of India

    # Try matching location from our database
    matched_loc = None
    for loc, coords in INDIAN_LOCATIONS.items():
        if loc in loc_lower or loc_lower in loc:
            lat, lon = coords
            matched_loc = loc
            break

    try:
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=5) as response:
            res_data = json.loads(response.read().decode())
            current = res_data.get("current_weather", {})
            w_code = current.get("weathercode", 0)
            condition = WMO_WEATHER_CODES.get(w_code, "Unknown")

            return {
                "location": location,
                "resolved_coordinate_location": matched_loc
                or "Default (Central India)",
                "temperature": f"{current.get('temperature')}°C",
                "windspeed": f"{current.get('windspeed')} km/h",
                "condition": condition,
                "status": "success",
            }
    except Exception as e:
        # Fallback to simulation/mock if external network call fails
        simulated_temp = round(random.uniform(24.0, 38.0), 1)
        simulated_condition = random.choice(
            ["Clear Sky", "Partly Cloudy", "Slight Rain"]
        )
        return {
            "location": location,
            "resolved_coordinate_location": matched_loc or "Default (Simulated)",
            "temperature": f"{simulated_temp}°C",
            "windspeed": "12 km/h",
            "condition": simulated_condition,
            "status": "simulated (API fallback)",
            "error": str(e),
        }
