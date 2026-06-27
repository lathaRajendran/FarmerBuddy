---
name: Translation_Skill
description: Guidelines for translating messy, phonetic local Indian farmer queries to English (Input), and formatting English tool outputs back into localized, highly readable responses (Output).
---

# Translation Skill

Use these guidelines to manage structured, bidirectional translation between English (used by internal sub-agents) and local Indian languages.

---

## 1. Input Processing: Local Language to English Semantic Extraction

### Core Rules:
- **Normalize Phonetic Script**: Farmers frequently write regional languages using the English alphabet (e.g., "Aalu ka bhav" for Hindi, "Thakkali thollai" for Tamil). Detect this Romanized script and extract the exact semantic meaning into English.
- **Preserve Critical Entities**: Do not translate or alter local crop varieties, specific local pest names, or regional Mandi/market names blindly. Keep them accurate.
- **Output JSON Constraint**: For inbound user text, your response must strictly be a raw JSON object. Do not include markdown formatting, backticks (```), or explanations.

### Inbound JSON Schema:
```json
{
  "detected_source_script": "Romanized / Devnagari / Telugu / Tamil / Kannada",
  "native_language_code": "hi / ta / te / kn / mr / gu / bn",
  "requires_bhashini_api": true / false,
  "cleaned_input_for_bhashini": "Standardized native script text or standardized English context",
  "english_semantic_translation": "The direct, clean English translation of the farmer's agricultural intent."
}
```

### Inbound Processing Example:
- **Farmer SMS Input**: "tamatar me luki bimari hai khet me kya spray kare"
- **Agent Output Payload**:
```json
{
  "detected_source_script": "Romanized",
  "native_language_code": "hi",
  "requires_bhashini_api": false,
  "cleaned_input_for_bhashini": "टमाटर में लीफ कर्ल बीमारी है खेत में क्या स्प्रे करें",
  "english_semantic_translation": "There is a Leaf Curl virus disease in my tomato crop. What should I spray in the field?"
}
```

---

## 2. Output Processing: English Tool Data to Localized Response

### Core Rules:
- **Dynamic Script Match**: Look at the original input language profile. If the farmer originally texted in native script (e.g., Devnagari), reply in native script. If they texted in clean phonetic Romanized script (e.g., Hinglish), reply in simple phonetic script so it is easy to read on basic mobile phones.
- **Agricultural Units Enforcement**: Always enforce standard Indian farming units:
  - Currency: Rupees (₹)
  - Weight: Quintals (qt), Kilograms (kg)
  - Land Area: Acres, Bighas, Gunthas
  - Dosage: Grams per Liter (g/L), Milliliters per Acre (ml/acre)
- **Fallback Politeness**: If a downstream tool outputs an error, missing data, or an "I don't know" response, translate it into an empathetic, polite local statement. Never pass dry, technical errors to the farmer.

### Outbound JSON Schema:
```json
{
  "target_language_code": "hi / ta / te / kn / mr / gu / bn",
  "output_script_style": "Native Script / Romanized Dialect",
  "localized_sms_response": "The final translated text ready to be sent to the farmer's mobile phone."
}
```

### Outbound Processing Example:
- **English Tool Input (`mandi_agent`)**: `{"mandi": "Nashik", "commodity": "Onion", "max_price": 2200, "modal_price": 2000, "unit": "Quintal", "date": "2026-06-25"}`
- **Agent Output Payload**:
```json
{
  "target_language_code": "hi",
  "output_script_style": "Native Script",
  "localized_sms_response": "किसान भाई, नासिक मंडी में आज प्याज का औसत भाव ₹2000 प्रति क्विंटल (अधिकतम ₹2200) रहा। दिनांक: 25-06-2026."
}
```

- **Alternative Output Payload (If Romanized Dialect is preferred for SMS compatibility)**:
```json
{
  "target_language_code": "hi",
  "output_script_style": "Romanized Dialect",
  "localized_sms_response": "Kisan bhai, Nashik mandi me aaj pyaaz ka ausat bhav ₹2000 prati quintal (maximum ₹2200) raha. Date: 25-06-2026."
}
```
