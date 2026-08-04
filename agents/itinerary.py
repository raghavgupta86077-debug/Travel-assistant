"""Builds the day-wise itinerary from flight, hotel, weather, and memory context."""
from langchain_core.messages import HumanMessage, SystemMessage

from config import llm
from state import TravelState


def itinerary_agent(state: TravelState) -> TravelState:
    prompt = f"""
Create a detailed travel itinerary.

User Query:
{state["user_query"]}

Flight Results:
{state["flight_results"]}

Hotel Results:
{state["hotel_results"]}

weather Results:
{state["weather_results"]}

memories:
{state["memories"]}

Create a day-wise itinerary with:
- Flight summary
- Hotel recommendation
- weather forcasting
- Places to visit
- Food suggestions
- Estimated travel plan
"""

    response = llm.invoke([
        SystemMessage(content="You are an expert travel planner."),
        HumanMessage(content=prompt),
    ])

    return {
        "itinerary": response.content,
        "messages": [response],
        "llm_calls": state.get("llm_calls", 0) + 1,
    }