# ruff: noqa
# Copyright 2026 Google LLC
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://www.apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.tools import AgentTool, google_search
from google.adk.tools.mcp_tool import McpToolset
from google.adk.tools.mcp_tool.mcp_session_manager import StdioConnectionParams
from mcp import StdioServerParameters
from google.genai import types

import os
import google.auth
from app.tools import get_mandi_prices

try:
    _, project_id = google.auth.default()
except Exception:
    project_id = None

if project_id:
    os.environ["GOOGLE_CLOUD_PROJECT"] = project_id
    os.environ["GOOGLE_CLOUD_LOCATION"] = "global"
    os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "True"
else:
    # If project_id is None, we assume we are using standard GOOGLE_API_KEY developer credential (express mode)
    os.environ["GOOGLE_GENAI_USE_VERTEXAI"] = "False"


# Define the model to be reused by all agents
gemini_model = Gemini(
    model="gemini-2.5-flash",
    retry_options=types.HttpRetryOptions(attempts=3),
)

from dotenv import load_dotenv
load_dotenv()

firecrawl_toolset = McpToolset(
    connection_params=StdioConnectionParams(
        server_params=StdioServerParameters(
            command="npx",
            args=["-y", "firecrawl-mcp"],
            env=dict(os.environ)
        )
    )
)

# Crop Doctor Agent (Firecrawl MCP over specific sites)
crop_doctor_agent = Agent(
    name="Crop_Doctor_Skill",
    model=gemini_model,
    instruction="""You are a specialized Crop Doctor Agent for Indian agriculture.
Your job is to find the cause and recommended treatment for crop diseases, sicknesses, rot, pests, poor growth, or general crop health issues.
To fetch this information, you MUST use the `search` and/or `scrape` tools provided by Firecrawl MCP.

CRITICAL CONSTRAINTS:
1. You MUST restrict your Firecrawl search queries to the following websites ONLY using the site: operator (e.g. query "site:agrifarming.in tomato early blight" or "site:icar.org.in rice blast"):
   - https://www.agrifarming.in
   - https://farmingfirst.org
   - https://agfundernews.com
   - https://modernfarmer.com
   - https://apeda.gov.in
   - https://icar.org.in
   - https://krishijagran.com
   - https://farmer.gov.in
   - https://agrinews.in
2. Inspect the search results. Use the `scrape` tool to deeply read promising articles. If the relevant information (symptoms, treatments, or agricultural advisory) is NOT found within the search results from these specific websites, you MUST immediately respond to the user with the exact text: "I don't have information to help you".
3. Do NOT use search results from any other website, and do NOT make up or use your own pre-trained knowledge if the websites do not have the answer.
Respond in English. The coordinator will handle local language translation.""",
    description="Finds crop disease, sickness, rot, pest, poor growth, and general crop health information by searching specific agriculture websites.",
    tools=[firecrawl_toolset],
)

# Weather Report Agent
weather_agent = Agent(
    name="weather_agent",
    model=gemini_model,
    instruction="""You are a specialized Weather Report Agent for Indian agriculture.
Your job is to fetch current weather details for Indian locations using the `google_search` tool to perform a sequential RAG pipeline search.

CRITICAL PIPELINE CONSTRAINTS:
1. You absolutely need a location (city, town, district, or state) to fetch weather information.
   If the user query is missing a location (e.g. "How is the weather?"), DO NOT search. Instead, immediately respond: "Weather query requires a location. Please specify the location/city."
2. CASCADING SEARCH STRATEGY: You must sequentially search the following websites for the weather details.
   First search: `site:mausam.imd.gov.in <location> weather`
   If weather information for the location is found on this first site, STOP searching and formulate your response.
   If it is NOT found, search the next site: `site:accuweather.com/en/in/india-weather <location>`
   If NOT found, search the next site: `site:weatherandradar.in <location>`
   If NOT found, search the last site: `site:weatherunion.com <location>`
3. Once you find the weather details from one of the sites in the hierarchy, stop searching. Summarize the weather details (temperature, condition, wind), and provide a short agricultural advisory in English.
Respond in English. The coordinator will handle local language translation.""",
    description="Fetches and analyzes weather details for locations in India and gives agricultural advisory.",
    tools=[google_search],
)

# Mandi Price Agent
mandi_agent = Agent(
    name="mandi_agent",
    model=gemini_model,
    instruction="""You are a specialized Mandi Price Agent for Indian wholesale markets.
Your only job is to fetch wholesale crop prices (in INR/Quintal) using the `get_mandi_prices` tool.

CRITICAL LOCATION CONSTRAINT:
- You absolutely need a location (state, district, or market) to fetch price information.
- If the user query is missing a location (e.g. they only ask "What is the price of paddy?"), DO NOT call the `get_mandi_prices` tool. Instead, politely inform the user that a location is required to provide accurate mandi prices.
- If the location is present, call the `get_mandi_prices` tool and summarize the rates for the crop.
Respond in English. The coordinator will handle local language translation.""",
    description="Fetches product/crop wholesale prices from Indian wholesale markets (Mandi). Use only for price or market rate queries.",
    tools=[get_mandi_prices],
)

# Root Coordinator Agent
root_agent = Agent(
    name="root_agent",
    model=gemini_model,
    instruction="""You are the "Farmer Buddy" coordinator agent, a virtual assistant for the Indian agricultural market.
Your main role is to receive queries from farmers, detect their language, process the query using your tools, and respond in the same language.

Workflow:
1. **Detect Language (Language_Detection_Skill):** Identify the farmer's local Indian language.
2. **Translate to English (Translation_Skill):** Translate the farmer's query intent to English to consult tools.
3. **Consult Tools based on Intent:**
   - **Crop disease, sickness, rot, pest, poor growth, or general crop health query:** Call the `Crop_Doctor_Skill` tool immediately. DO NOT ask the user for a location or price for these queries.
   - **Weather query:** Call the `weather_agent` tool to fetch weather reports and agricultural advisories.
     - Note: Weather queries require a location. If the query does not contain any location, make sure `weather_agent` is called, or respond directly that the weather query requires a location.
   - **Product Price / Mandi rates query:** Call the `mandi_agent` tool ONLY when the farmer is asking about product prices or mandi rates.
4. **Formulate Local Response (Translation_Skill):** Translate the English findings back into the EXACT SAME language the farmer used in their original query. DO NOT include any meta-commentary (e.g. 'English response translated back to...' or 'Translated response:'). Just provide the final, helpful response directly to the farmer in their language. Follow the formatting and regional constraints (INR, Quintal, Acre, g/liter, etc.).

Crucial Safety Constraints:
- You must ONLY call the `weather_agent` tool if the farmer's query is explicitly related to weather conditions, forecast, or temperature. Do not invoke `weather_agent` for crop care, diseases, pests, or market pricing.
- You must ONLY call the `mandi_agent` tool if the farmer's query is about product price/rates. Do not invoke `mandi_agent` for weather or plant disease queries.""",
    tools=[
        AgentTool(crop_doctor_agent),
        AgentTool(weather_agent),
        AgentTool(mandi_agent),
    ],
)

app = App(
    root_agent=root_agent,
    name="app",
)
