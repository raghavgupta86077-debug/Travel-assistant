"""Interactive CLI menu: plan a trip, view/delete history, or exit."""
from langchain_core.messages import HumanMessage

from db import pool
from graph import app
from memory_client import (
    search_memory,
    get_all_memories,
    delete_memory,
    delete_all_memories,
)


def _memory_text(m):
    """mem0's return shape varies by version — entries can be plain strings
    or dicts with a 'memory' key. Handle both safely."""
    if isinstance(m, dict):
        return m.get("memory", str(m))
    return str(m)


def _memory_id(m):
    """Extract the memory's id (needed to delete a specific entry later)."""
    if isinstance(m, dict):
        return m.get("id")
    return None


def _print_memories(past_memories, label="Your travel history"):
    if past_memories:
        print(f"\n📜 {label}:")
        for m in past_memories:
            print(f"[{_memory_id(m)}] {_memory_text(m)}")
    else:
        print("\nNo history found.")


def _plan_trip(user_id: str):
    user_input = input("Enter your travel destination: ")

    show_history = input("Do you want to see related travel history first? (y/n): ").strip().lower()
    if show_history == "y":
        _print_memories(search_memory(user_id, user_input), label="Related travel history")

    config = {"configurable": {"thread_id": f"user-{user_id}"}}

    app.invoke(
        {
            "messages": [HumanMessage(content=user_input)],
            "user_query": user_input,
            "flight_results": "",
            "hotel_results": "",
            "itinerary": "",
            "llm_calls": 0,
            "user_id": user_id,
            "memories": "",
        },
        config=config,
    )

    print("\n\n✅ Trip generated successfully!")


def _view_history(user_id: str):
    _print_memories(get_all_memories(user_id))


def _delete_one(user_id: str):
    past_memories = get_all_memories(user_id)
    if not past_memories:
        print("\nNo history found for this user.")
        return

    _print_memories(past_memories)
    mem_id = input("\nEnter the memory ID to delete: ").strip()
    delete_memory(mem_id)
    print("Memory deleted.")


def _delete_all(user_id: str):
    confirm = input(
        f"This will delete ALL history for '{user_id}'. Type 'yes' to confirm: "
    ).strip().lower()
    if confirm == "yes":
        delete_all_memories(user_id)
        print("All memories deleted for this user.")
    else:
        print("Cancelled.")


ACTIONS = {
    "1": _plan_trip,
    "2": _view_history,
    "3": _delete_one,
    "4": _delete_all,
}

MENU_PROMPT = (
    "\nDo you want to (1) plan a trip, (2) view history, "
    "(3) delete one memory, (4) delete all your history, "
    "or (5) exit? Enter 1-5: "
)


def run():
    try:
        user_id = input("Enter your user ID (or name): ").strip() or "anonymous"

        while True:
            action = input(MENU_PROMPT).strip()

            if action == "5":
                print("Goodbye!")
                break

            handler = ACTIONS.get(action)
            if handler:
                handler(user_id)
            else:
                print("Invalid option. Please enter 1-5.")

    finally:
        # Always close the pool cleanly on exit — even on Ctrl+C or an error —
        # so its worker threads shut down instead of hanging.
        pool.close()