"""Generates flight guidance using AviationStack MCP data + the LLM."""
import asyncio

from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from config import llm
from state import TravelState
from mcp_client import aviation_mcp_call

FLIGHT_AGENT_PROMPT = """
  You are a travel flight expert.

  user query:{query}

  Airport information:
  {airport_data}

  Airline_information:
  {airline_data}

  Generate:
  1. Likely departure airport
2. Likely arrival airport
3. Airlines serving this route
4. Typical flight duration
5. Estimated airfare range
6. Peak season pricing warning
7. Booking advice

Return concise travel guidance.
"""


def flight_agent(state: TravelState):
    query = state["user_query"]

    flight_data = "Flight info is unavailable"

    try:
        airports = asyncio.run(aviation_mcp_call("list_airports"))
        airlines = asyncio.run(aviation_mcp_call("list_airlines"))

        prompt = FLIGHT_AGENT_PROMPT.format(
            query=query,
            airport_data=str(airports)[:3000],
            airline_data=str(airlines)[:3000],
        )

        response = llm.invoke([
            SystemMessage(content="You are an expert travel flight planner."),
            HumanMessage(content=prompt),
        ])

        flight_data = response.content

    except Exception as e:
        print(e)

    return {
        "flight_results": flight_data,
        "messages": [AIMessage(content="Flight details generated")],
        "llm_calls": state.get("llm_calls", 0) + 1,
    }