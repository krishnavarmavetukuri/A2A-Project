"""
Jeff Agent Server
-----------------
This file launches Jeff's A2A Agent using the Starlette server.

The agent exposes an Agent Card that allows other agents or clients
to discover its capabilities.

Author: Your Name
Year: 2026
"""

# ---------------------------------------------------------
# A2A Agent Card Types
# ---------------------------------------------------------
# These classes define the metadata describing the agent,
# its capabilities, and the skills it offers.
from a2a.types import (
    AgentCapabilities,
    AgentCard,
    AgentSkill,
)

# ---------------------------------------------------------
# Local Agent Logic
# ---------------------------------------------------------
# JeffAgent contains the main agent implementation
# (supported content types, reasoning logic, etc.)
from agent import JeffAgent

# Request handling utilities provided by the A2A SDK
from a2a.server.request_handlers import DefaultRequestHandler

# Executor that runs the agent when a request arrives
from agent_executor import JeffAgentExecutor

# Simple in-memory storage for tasks
from a2a.server.tasks import InMemoryTaskStore

# Starlette application wrapper for hosting A2A agents
from a2a.server.apps import A2AStarletteApplication

# ASGI server used to run the application
import uvicorn


def main(host: str = "localhost", port: int = 10004):
    """
    Entry point for launching Jeff's Agent server.

    Parameters
    ----------
    host : str
        Host address where the agent will run.
    port : int
        Port number for the agent server.

    Example
    -------
    uv run jeff_agent/__main__.py
    """

    # ---------------------------------------------------------
    # Step 1: Define Agent Skill
    # ---------------------------------------------------------
    # A skill describes something the agent is capable of doing.
    # In this example, Jeff helps schedule badminton games.
    skill = AgentSkill(
        id="schedule_badminton",
        name="Badminton Scheduling Tool",
        description="Helps find Jeff's availability for playing badminton.",
        tags=["scheduling", "calendar", "badminton"],
        examples=[
            "Are you free to play badminton on 2026-11-05?",
            "When can we play badminton this weekend?"
        ],
    )

    # ---------------------------------------------------------
    # Step 2: Define the Agent Card
    # ---------------------------------------------------------
    # The Agent Card is a standardized discovery document.
    # Other agents can fetch it at:
    #
    # http://localhost:10004/.well-known/agent-card.json
    #
    agent_card = AgentCard(
        name="Jeff's Agent",
        description="AI assistant that helps schedule badminton games with Jeff.",
        url=f"http://{host}:{port}/",
        version="1.0.0",

        # Supported content formats (text, json, etc.)
        defaultInputModes=JeffAgent.SUPPORTED_CONTENT_TYPES,
        defaultOutputModes=JeffAgent.SUPPORTED_CONTENT_TYPES,

        # Agent capability configuration
        capabilities=AgentCapabilities(),

        # Skills exposed by this agent
        skills=[skill],
    )

    # ---------------------------------------------------------
    # Step 3: Create Request Handler
    # ---------------------------------------------------------
    # The request handler connects incoming A2A requests
    # with the agent executor that performs the work.
    request_handler = DefaultRequestHandler(
        agent_executor=JeffAgentExecutor(),
        task_store=InMemoryTaskStore(),

        # Optional: Push notifications for async task updates
        # push_notifier=InMemoryPushNotifier(httpx_client),
    )

    # ---------------------------------------------------------
    # Step 4: Build the A2A Web Application
    # ---------------------------------------------------------
    server = A2AStarletteApplication(
        agent_card=agent_card,
        http_handler=request_handler,
    )

    # ---------------------------------------------------------
    # Step 5: Start the Server
    # ---------------------------------------------------------
    # This launches the ASGI server using Uvicorn.
    uvicorn.run(
        server.build(),
        host=host,
        port=port,
    )


# ---------------------------------------------------------
# Script Entry Point
# ---------------------------------------------------------
# Runs when the file is executed directly.
if __name__ == "__main__":
    main()