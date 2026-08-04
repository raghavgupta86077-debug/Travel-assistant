"""Searches hotel options via the Tavily MCP tool."""
import asyncio

from langchain_core.messages import AIMessage

from state import TravelState
from mcp_client import tavily_mcp_search


def hotel_agent(state: TravelState) -> TravelState:
    query = state["user_query"]

    hotel_results = asyncio.run(tavily_mcp_search(query))

    return {
        "hotel_results": hotel_results,
        "messages": [AIMessage(content=f"Hotel Search Results:\n\n{hotel_results}")],
        "llm_calls": state.get("llm_calls", 0) + 1,
    }