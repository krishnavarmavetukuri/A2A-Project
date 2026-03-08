"""
mark_agent/tools.py
Author: Mark Agent System
Year: 2026

This module defines a custom CrewAI tool used by the MarkAgent.

Purpose:
--------
Provide a simple calendar availability checker that the AI agent
can call to determine whether Mark is available on a specific date.

Architecture Flow:
User Question -> Agent -> AvailabilityTool -> get_availability() -> Response

NOTE:
-----
The availability data here is intentionally mocked (FAKE_AVAILABILITY)
for demonstration/testing purposes. In a real production system, this
would connect to:
- Google Calendar API
- Outlook Calendar
- Internal scheduling system
"""

# -------------------------------------------------------------------
# Mock Calendar Data (for demo/testing)
# -------------------------------------------------------------------
# Dictionary simulating Mark's calendar availability.
# Keys are dates (YYYY-MM-DD), values describe availability.
# In a real system this data would come from a database or calendar API.

FAKE_AVAILABILITY = {
    "2026-11-09": "Busy all day",
    "2026-11-10": "Available from 11:00 AM to 03:00 PM",
    "2026-11-11": "Available from 11:00 AM to 03:00 PM",
    "2026-11-13": "Available all day",
    "2026-11-14": "Busy all day",
}


# -------------------------------------------------------------------
# Core Availability Function
# -------------------------------------------------------------------
def get_availability(date_str: str) -> dict[str, str]:
    """
    Simulates checking Mark's availability on a specific date.

    Args:
        date_str (str):
            Date string in ISO format (YYYY-MM-DD).

    Returns:
        dict[str, str]:
            A JSON-like dictionary describing the availability status.

            Possible responses:
            - completed → availability found
            - input_required → date not available in dataset
            - error → invalid input
    """

    # Validate input
    if not date_str:
        return {"status": "error", "message": "No date provided."}

    # Look up availability in the mock calendar
    availability = FAKE_AVAILABILITY.get(date_str)

    # If availability information exists
    if availability:
        return {
            "status": "completed",
            "message": f"On {date_str}, Mark is {availability}.",
        }

    # If the date is not in the dataset
    return {
        "status": "input_required",
        "message": f"Mark's schedule is unknown for {date_str}. Please ask about another date.",
    }


# -------------------------------------------------------------------
# CrewAI Tool Definition
# -------------------------------------------------------------------
from crewai.tools import BaseTool


class AvailabilityTool(BaseTool):
    """
    CrewAI Tool that allows the agent to check calendar availability.

    The AI agent can call this tool when it needs to verify
    Mark's availability for a specific date.
    """

    # Name displayed to the agent
    name: str = "Calendar Availability Checker"

    # Description used by the LLM to decide when to use this tool
    description: str = "Checks Mark's availability for a given date."

    def _run(self, date: str) -> str:
        """
        Executes the availability check.

        Args:
            date (str): Date in YYYY-MM-DD format.

        Returns:
            str: Human-readable message describing availability.
        """

        # Call the core availability function
        result = get_availability(date)

        # Return only the message for the agent response
        return result["message"]