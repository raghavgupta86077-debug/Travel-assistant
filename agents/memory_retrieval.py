"""Retrieves relevant long-term memories (mem0) for the current query."""
from langchain_core.messages import AIMessage

from state import TravelState
from memory_client import search_memory


def memory_retrieval_agent(state: TravelState):
    relevant = search_memory(state["user_id"], state["user_query"])

    memory_text = (
        "\n".join(m.get("memory", "") for m in relevant)
        if relevant else "No prior preferences found."
    )

    return {
        "memories": memory_text,
        "messages": [AIMessage(content="Retrieved user preferences from memory")],
    }