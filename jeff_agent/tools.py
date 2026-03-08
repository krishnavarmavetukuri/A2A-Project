"""
Jeff Agent Tools
----------------
This module contains tools that JeffAgent can use to answer questions.

Tools represent actions the AI agent can take to retrieve or compute
information instead of hallucinating answers.

In this example we simulate Jeff Bezos's badminton calendar using
a fake in-memory dataset.

Author: Your Name
Year: 2026
"""

# =========================================================
# Simulated Calendar Data
# =========================================================
# This dictionary acts as a mock calendar for Jeff's
# badminton schedule.
#
# In a real production system this would likely come from:
# - Google Calendar API
# - Microsoft Outlook API
# - A company database
# - A scheduling microservice
#
# Format:
# "YYYY-MM-DD" : "availability description"

FAKE_AVAILABILITY = {
    "2026-11-09": "Available from 4:00 PM to 6:00 PM",
    "2026-11-10": "Available from 10:00 AM to 12:00 PM",
    "2026-11-11": "Available from 11:00 AM to 12:00 PM",
    "2026-11-12": "Busy all afternoon (1:00 PM – 5:00 PM)",
    "2026-11-13": "Available all day",
}


# =========================================================
# Tool: Get Jeff's Availability
# =========================================================
def get_availability(date_str: str) -> dict[str, str]:
    """
    Tool used by JeffAgent to check Jeff's badminton schedule.

    The AI agent calls this tool whenever it needs to determine
    whether Jeff is available on a specific date.

    Parameters
    ----------
    date_str : str
        A date string in the format "YYYY-MM-DD".

    Returns
    -------
    dict
        A structured dictionary describing the result.

        Possible status values:
        - "completed"       → availability found
        - "input_required"  → Jeff unavailable, ask another date
        - "error"           → invalid request

    Example
    -------
    get_availability("2026-11-10")

    Returns:
    {
        "status": "completed",
        "message": "On 2026-11-10, Jeff is Available from 10:00 AM to 12:00 PM."
    }
    """

    # -----------------------------------------------------
    # Step 1: Validate Input
    # -----------------------------------------------------
    if not date_str:
        return {
            "status": "error",
            "message": "No date provided.",
        }

    # -----------------------------------------------------
    # Step 2: Lookup Date in Calendar
    # -----------------------------------------------------
    availability = FAKE_AVAILABILITY.get(date_str)

    # -----------------------------------------------------
    # Step 3: Return Availability
    # -----------------------------------------------------
    if availability:
        return {
            "status": "completed",
            "message": f"On {date_str}, Jeff is {availability}.",
        }

    # -----------------------------------------------------
    # Step 4: Handle Unavailable Dates
    # -----------------------------------------------------
    return {
        "status": "input_required",
        "message": (
            f"He is not available on {date_str}. "
            "Please ask about another date."
        ),
    }