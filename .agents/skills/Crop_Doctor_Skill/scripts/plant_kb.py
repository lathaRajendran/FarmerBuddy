import json
import os


def search_plant_kb(crop: str, problem: str | None = None) -> dict:
    """Searches the local plant knowledgebase for a specific crop and problem."""
    kb_path = os.path.join(
        os.path.dirname(os.path.dirname(__file__)), "resources", "plant_kb_data.json"
    )
    try:
        with open(kb_path) as f:
            data = json.load(f)
    except Exception as e:
        return {"error": f"Failed to load plant knowledgebase: {e!s}"}

    crops_data = data.get("crops", {})
    crop_lower = crop.lower().strip()

    # Simple mapping for common Indian local names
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
    }

    mapped_crop = crop_mapping.get(crop_lower, crop_lower)

    if mapped_crop not in crops_data:
        # Fallback to substring matching
        found = False
        for c in crops_data:
            if c in mapped_crop or mapped_crop in c:
                mapped_crop = c
                found = True
                break
        if not found:
            return {
                "message": f"Crop '{crop}' not found in knowledgebase. Available crops: {', '.join(crops_data.keys())}."
            }

    crop_info = crops_data[mapped_crop]

    if not problem:
        return {
            "crop": mapped_crop,
            "available_diseases_and_pests": list(crop_info.keys()),
        }

    problem_lower = problem.lower().strip()
    # Match problem/disease
    matched_disease = None
    for disease_name, details in crop_info.items():
        if (
            disease_name in problem_lower
            or problem_lower in disease_name
            or any(
                word in details.get("symptoms", "").lower()
                for word in problem_lower.split()
            )
        ):
            matched_disease = disease_name
            break

    if matched_disease:
        return {
            "crop": mapped_crop,
            "disease": matched_disease,
            "symptoms": crop_info[matched_disease]["symptoms"],
            "cure": crop_info[matched_disease]["cure"],
        }

    # Return all problems for that crop if no specific match
    return {
        "crop": mapped_crop,
        "message": f"No direct match for problem '{problem}'. Here are the available conditions for {mapped_crop}:",
        "conditions": crop_info,
    }
