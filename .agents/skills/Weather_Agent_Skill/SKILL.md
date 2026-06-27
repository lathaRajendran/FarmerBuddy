---
name: Weather_Agent_Skill
description: Instructions for checking, fetching, and analyzing weather reports on the fly for agricultural purposes in India.
---

# Weather Agent Skill

This skill outlines guidelines and parameters for validating and fetching real-time weather information and delivering actionable agricultural advisories to Indian farmers.

## Core Directives

1. **Verify Location Parameter:**
   - Weather queries *must* have an explicit location (city, town, district, or state in India).
   - If the user query is missing a location, the Weather Agent must not execute the weather lookup. Instead, it must immediately output: `"Weather query requires a location. Please specify the location/city."`

2. **Retrieve Live Weather:**
   - Use the `get_weather_report` tool to fetch current conditions (temperature, weather code, wind speed).

3. **Formulate Agricultural Advisory:**
   - **Precipitation/Rain/Storm:** Advise farmers to postpone chemical sprayings, pest treatments, or irrigation. Ensure proper field drainage to prevent waterlogging.
   - **High Heat/Drought:** Recommend timely light irrigations in early mornings or evenings to protect crop roots.
   - **Overcast/High Humidity:** Advise farmers to monitor crops closely for signs of fungal infections (blights, mildews) and maintain proper spacing/pruning.

4. **Formatting Output:**
   - Keep summaries concise and deliver advisory notes clearly using lists.
   - Outputs should be written in English (the root coordinator will translate them back to the farmer's local language).
