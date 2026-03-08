"""
elon_agent/tools.py
Author: Elon Agent System
Year: 2026

This module provides simple in-memory tools used by the Host Agent
to manage badminton court schedules.

Purpose
-------
These tools simulate a badminton court booking system so that
the Host Agent can:

1. Check court availability for a given date
2. Book a court slot for a group

NOTE
----
This implementation uses a dummy in-memory database purely for
demonstration/testing. In a production environment, this would
typically connect to:

• A real booking API
• A database
• A sports facility management system
"""

from typing import Dict
from datetime import datetime


# -------------------------------------------------------------------
# In-Memory Court Schedule Database
# -------------------------------------------------------------------
# Structure:
#
# {
#   "YYYY-MM-DD": {
#        "08:00": "unknown" | "busy" | "player_name",
#        "09:00": "unknown",
#        "10:00": "unknown"
#   }
# }
#
# "unknown"  → slot available
# "busy"     → blocked slot
# "name"     → booked by that person

COURT_SCHEDULE: Dict[str, Dict[str, str]] = {
    "2026-11-10": {"08:00": "unknown", "09:00": "unknown", "10:00": "unknown"},
    "2026-11-11": {"08:00": "unknown", "09:00": "unknown", "10:00": "busy", "11:00": "available"},
    "2026-11-12": {"08:00": "unknown", "09:00": "unknown", "10:00": "unknown"},
}


# -------------------------------------------------------------------
# Schedule Initialization (Dummy)
# -------------------------------------------------------------------
def generate_court_schedule():
    """
    Dummy initialization method.

    In a real-world system this function might:
    • Pull court schedules from a database
    • Sync with a sports facility API
    • Generate dynamic slots based on operating hours
    """
    print("Dummy schedule initialized with fixed test dates and times.")


# Initialize dummy schedule when module loads
generate_court_schedule()


# -------------------------------------------------------------------
# Tool 1 — List Court Availability
# -------------------------------------------------------------------
def list_court_availabilities(date: str) -> dict:
    """
    Returns available and booked badminton court slots for a given date.

    Args:
        date (str):
            Date in format YYYY-MM-DD.

    Returns:
        dict:
            {
                status: "success" | "error",
                message: description,
                available_slots: list[str],
                booked_slots: dict[str, str]
            }
    """

    # Check if the requested date exists
    if date not in COURT_SCHEDULE:
        return {
            "status": "error",
            "message": f"No schedule found for {date}. Try another date.",
            "schedule": {},
        }

    daily_schedule = COURT_SCHEDULE[date]

    # Identify free slots
    available_slots = [
        time for time, status in daily_schedule.items()
        if status == "unknown"
    ]

    # Identify already booked slots
    booked_slots = {
        time: owner
        for time, owner in daily_schedule.items()
        if owner != "unknown"
    }

    return {
        "status": "success",
        "message": f"Court schedule for {date}.",
        "available_slots": available_slots,
        "booked_slots": booked_slots,
    }


# -------------------------------------------------------------------
# Tool 2 — Book a Court Slot
# -------------------------------------------------------------------
def book_badminton_court(
    date: str,
    start_time: str,
    end_time: str,
    reservation_name: str
) -> dict:
    """
    Books a badminton court for a specific time slot.

    NOTE:
    This simplified demo version only supports booking
    a single 1-hour slot (start_time). The end_time
    parameter is currently ignored.

    Args:
        date (str):
            Booking date (YYYY-MM-DD)

        start_time (str):
            Start time of the slot (e.g., "08:00")

        end_time (str):
            End time of booking (ignored in this demo)

        reservation_name (str):
            Name of the person or group making the booking

    Returns:
        dict:
            {
                status: "success" | "error",
                message: booking result
            }
    """

    # Validate date
    if date not in COURT_SCHEDULE:
        return {
            "status": "error",
            "message": f"No schedule available for {date}.",
        }

    # Validate time slot
    if start_time not in COURT_SCHEDULE[date]:
        return {
            "status": "error",
            "message": "Invalid time slot. Try 08:00, 09:00, or 10:00.",
        }

    # Check if slot already booked
    if COURT_SCHEDULE[date][start_time] != "unknown":
        return {
            "status": "error",
            "message": f"Slot {start_time} on {date} already booked by "
                       f"{COURT_SCHEDULE[date][start_time]}.",
        }

    # Reserve the slot
    COURT_SCHEDULE[date][start_time] = reservation_name

    return {
        "status": "success",
        "message": f"Successfully booked {date} at {start_time} for {reservation_name}.",
    }