"""Builds and compiles the travel-planning LangGraph pipeline."""
from langgraph.graph import StateGraph, START, END

from config import checkpoint
from state import TravelState
from db import checkpointer

from agents.memory_retrieval import memory_retrieval_agent
from agents.flight import flight_agent
from agents.hotel import hotel_agent
from agents.weather import weather_agent
from agents.itinerary import itinerary_agent
from agents.final import final_agent

checkpoint("agent imports done (mem0 + mcp_client initialized)")

_graph = StateGraph(TravelState)

_graph.add_node("memory_retrieval_agent", memory_retrieval_agent)
_graph.add_node("flight_agent", flight_agent)
_graph.add_node("hotel_agent", hotel_agent)
_graph.add_node("weather_agent", weather_agent)
_graph.add_node("itinerary_agent", itinerary_agent)
_graph.add_node("final_agent", final_agent)

_graph.add_edge(START, "memory_retrieval_agent")
_graph.add_edge("memory_retrieval_agent", "flight_agent")
_graph.add_edge("flight_agent", "hotel_agent")
_graph.add_edge("hotel_agent", "weather_agent")
_graph.add_edge("weather_agent", "itinerary_agent")
_graph.add_edge("itinerary_agent", "final_agent")
_graph.add_edge("final_agent", END)

app = _graph.compile(checkpointer=checkpointer)
checkpoint("graph compiled")