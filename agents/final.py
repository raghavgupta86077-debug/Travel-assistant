"""Streams the final travel report and saves the trip to long-term memory."""
from langchain_core.messages import AIMessage, HumanMessage, SystemMessage

from config import llm
from state import TravelState
from memory_client import add_memory


def final_agent(state: TravelState) -> TravelState:
    final_prompt = f"""
Generate the final travel report.

Flight Details:
{state["flight_results"]}

Hotel Details:
{state["hotel_results"]}

Travel Itinerary:
{state["itinerary"]}

Generate a clean, friendly, professional travel plan.
"""

    full_response = ""

    print("\n🤖 Travel Assistant\n")
    print("-" * 60)

    add_memory(
        state["user_id"],
        f"User planned trip: {state['user_query']}. Itinerary: {state['itinerary'][:500]}",
    )

    for chunk in llm.stream([
        SystemMessage(content="You are an expert travel assistant."),
        HumanMessage(content=final_prompt),
    ]):
        if chunk.content:
            print(chunk.content, end="", flush=True)
            full_response += chunk.content

    print("\n" + "-" * 60)

    return {
        "messages": [AIMessage(content=full_response)],
        "llm_calls": state.get("llm_calls", 0) + 1,
    }