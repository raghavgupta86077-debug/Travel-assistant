"""Fetches current weather + forecast for the extracted destination city."""
import asyncio

from langchain_core.messages import AIMessage

from state import TravelState
from mcp_client import extract_destination, weather_mcp_search, forecast_mcp_search


def weather_agent(state: TravelState):
    city = extract_destination(state["user_query"])

    weather_data = asyncio.run(weather_mcp_search(city))
    forecast_data = asyncio.run(forecast_mcp_search(city))

    return {
        "weather_results": f"""
          current_weather:
          {weather_data}

           Forecast_data:
           {forecast_data}""",
        "messages": [AIMessage(content="weather information fetched")],
    }