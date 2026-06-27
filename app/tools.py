import importlib.util
import os
import sys

# In-memory Mandi database representing wholesale prices in India (INR per Quintal)
MANDI_DATABASE = {
    "rice": {
        "punjab": [
            {"mandi": "Khanna Mandi", "price_range": "2200 - 2450", "average": 2325}
        ],
        "haryana": [
            {"mandi": "Karnal Mandi", "price_range": "2150 - 2380", "average": 2265}
        ],
        "west bengal": [
            {"mandi": "Burdwan Mandi", "price_range": "2050 - 2250", "average": 2150}
        ],
        "uttar pradesh": [
            {"mandi": "Bareilly Mandi", "price_range": "2100 - 2300", "average": 2200}
        ],
    },
    "wheat": {
        "madhya pradesh": [
            {"mandi": "Indore Mandi", "price_range": "2300 - 2550", "average": 2425}
        ],
        "punjab": [
            {"mandi": "Ludhiana Mandi", "price_range": "2275 - 2450", "average": 2362}
        ],
        "uttar pradesh": [
            {"mandi": "Hapur Mandi", "price_range": "2250 - 2420", "average": 2335}
        ],
    },
    "cotton": {
        "gujarat": [
            {"mandi": "Rajkot Mandi", "price_range": "6500 - 7200", "average": 6850}
        ],
        "maharashtra": [
            {"mandi": "Amravati Mandi", "price_range": "6300 - 7000", "average": 6650}
        ],
        "telangana": [
            {"mandi": "Warangal Mandi", "price_range": "6200 - 6850", "average": 6525}
        ],
    },
    "tomato": {
        "maharashtra": [
            {"mandi": "Nashik Mandi", "price_range": "1500 - 2500", "average": 2000}
        ],
        "karnataka": [
            {"mandi": "Kolar Mandi", "price_range": "1800 - 2800", "average": 2300}
        ],
        "delhi": [
            {"mandi": "Azadpur Mandi", "price_range": "2000 - 3200", "average": 2600}
        ],
    },
    "potato": {
        "uttar pradesh": [
            {"mandi": "Agra Mandi", "price_range": "1200 - 1650", "average": 1425}
        ],
        "west bengal": [
            {"mandi": "Hooghly Mandi", "price_range": "1300 - 1750", "average": 1525}
        ],
        "maharashtra": [
            {"mandi": "Nashik Mandi", "price_range": "1100 - 1800", "average": 1450}
        ],
    },
    "onion": {
        "gujarat": [
            {"mandi": "Surat Mandi", "price_range": "600 - 2100", "average": 1350}
        ],
        "maharashtra": [
            {"mandi": "Nashik Mandi", "price_range": "1200 - 2200", "average": 1800}
        ]
    }
}


def resolve_mandi_geography(location_name):
    # Standardize to lowercase for safe matching
    loc = location_name.lower().strip()
    
    # Pre-mapped database of major Indian agricultural hubs
    geo_map = {
        "nashik": {"state": "Maharashtra", "district": "Nashik", "market": "Nashik"},
        "nasik": {"state": "Maharashtra", "district": "Nashik", "market": "Nashik"},
        "guntur": {"state": "Andhra Pradesh", "district": "Guntur", "market": "Guntur"},
        "alwar": {"state": "Rajasthan", "district": "Alwar", "market": "Alwar"},
        "nagpur": {"state": "Maharashtra", "district": "Nagpur", "market": "Nagpur Orange Mandi"}
    }
    
    return geo_map.get(loc, {"state": None, "district": None, "market": None})





def get_mandi_prices(crop: str, state: str | None = None) -> dict:
    """Fetches the latest wholesale product price (mandi prices) from wholesale markets in India.

    Args:
        crop: The agricultural product or crop (e.g. rice, wheat, cotton, tomato, potato).
        state: Optional state or location name (e.g. Punjab, Surat, Nashik).

    Returns:
        A dictionary containing wholesale market rates (in INR/Quintal).
    """
    crop_lower = crop.lower().strip()

    # Map synonyms
    crop_mapping = {
        "paddy": "rice",
        "dhan": "rice",
        "chawal": "rice",
        "gehun": "wheat",
        "kanak": "wheat",
        "tamatar": "tomato",
        "aalu": "potato",
        "aloo": "potato",
        "kapas": "cotton",
        "pyaz": "onion",
        "pyaaz": "onion"
    }
    mapped_crop = crop_mapping.get(crop_lower, crop_lower)

    if mapped_crop not in MANDI_DATABASE:
        return {
            "error": f"Crop '{crop}' not found in Mandi price database. Available crops: {', '.join(MANDI_DATABASE.keys())}."
        }

    crop_mandi_info = MANDI_DATABASE[mapped_crop]

    if state:
        loc_lower = state.lower().strip()
        
        # Try to resolve generic geography (legacy support)
        geo_info = resolve_mandi_geography(loc_lower)
        if geo_info["state"]:
            loc_lower = geo_info["state"].lower()

        matched_state = None
        # Check if loc matches state OR mandi name
        for st, markets in crop_mandi_info.items():
            if loc_lower in st or st in loc_lower:
                matched_state = st
                break
            for m in markets:
                if loc_lower in m["mandi"].lower():
                    matched_state = st
                    break
            if matched_state:
                break

        if matched_state:
            return {
                "crop": mapped_crop,
                "state": matched_state,
                "markets": crop_mandi_info[matched_state],
            }
        else:
            return {
                "crop": mapped_crop,
                "message": f"No Mandi data for location '{state}'. Showing all available locations.",
                "data": crop_mandi_info,
            }

    return {"crop": mapped_crop, "data": crop_mandi_info}
