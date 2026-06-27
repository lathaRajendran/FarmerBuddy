---
name: Crop_Doctor_Skill
description: Guidelines for searching crop disease, sickness, rot, or pest treatments from trusted agricultural websites using google search grounding.
---

# Crop Doctor Skill

Use these guidelines to search, analyze, and deliver solutions to crop sicknesses, pests, rots, and diseases.

## Core Directives

1. **Information Retrieval via Google Search:**
   - Execute search queries restricted only to these authorized sites:
     - `https://www.agrifarming.in`
     - `https://farmingfirst.org`
     - `https://agfundernews.com`
     - `https://modernfarmer.com`
     - `https://apeda.gov.in`
     - `https://icar.org.in`
     - `https://krishijagran.com`
     - `https://farmer.gov.in`
     - `https://agrinews.in`

2. **Strict Fallback Check:**
   - If the search results from the above sites do not contain the answer, you must respond with: `"I don't have information to help you"`.

3. **Offline Mode / Database Fallback:**
   - The local plant knowledgebase dataset is preserved under `resources/plant_kb_data.json` for diagnostic references.
