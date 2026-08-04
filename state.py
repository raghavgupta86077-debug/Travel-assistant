"""LangGraph state definition shared by every agent."""
import operator
from typing import TypedDict, Annotated

from langchain_core.messages import AnyMessage


class TravelState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]
    user_query: str
    flight_results: str
    hotel_results: str
    itinerary: str
    llm_calls: int
    weather_results: str
    user_id: str
    memories: str