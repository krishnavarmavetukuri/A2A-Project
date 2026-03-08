"""
Mark Agent Server
-----------------
This module launches Mark's A2A agent server.

The agent exposes an Agent Card so that other agents or clients
can discover its capabilities and interact with it.

This server uses:
• A2A protocol
• Starlette web framework
• Uvicorn ASGI server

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
# MarkAgent contains the reasoning logic and supported
# content types for this agent.
from agent import MarkAgent

# Request handler that connects incoming A2A requests
# to the agent executor.
from a2a.server.request_handlers import DefaultRequestHandler

# Executor responsible for running the agent when requests arrive.
from agent_executor import MarkAgentExecutor

# In-memory task storage used for managing active tasks.
from a2a.server.tasks import InMemoryTaskStore

# Starlette-based application wrapper for hosting A2A agents.
from a2a.server.apps import A2AStarletteApplication

# ASGI server used to run the web application.
import uvicorn


def main(host: str = "localhost", port: int = 10005):
    """
    Entry point for launching Mark's Agent server.

    Parameters
    ----------
    host : str
        Host address where the agent server will run.

    port : int
        Port number for the agent server.

    Example
    -------
    uv run mark_agent/__main__.py
    """

    # -----------------------------------------------------
    # Step 1: Define Agent Skill
    # -----------------------------------------------------
    # Skills describe what the agent can do.
    # In this case, Mark helps schedule badminton games.
    skill = AgentSkill(
        id="schedule_badminton",
        name="Badminton Scheduling Tool",
        description="Helps find Mark's availability for playing badminton.",
        tags=["scheduling", "calendar", "badminton"],
        examples=[
            "Are you free to play badminton on 2026-11-05?",
            "When can we play badminton this weekend?"
        ],
    )

    # -----------------------------------------------------
    # Step 2: Define Agent Card
    # -----------------------------------------------------
    # The Agent Card is a discovery document that allows
    # other agents to understand what this agent can do.
    #
    # It becomes available at:
    # http://localhost:10005/.well-known/agent-card.json
    agent_card = AgentCard(
        name="Mark's Agent",
        description="AI assistant that helps schedule badminton games with Mark.",
        url=f"http://{host}:{port}/",
        version="1.0.0",

        # Supported input/output formats
        defaultInputModes=MarkAgent.SUPPORTED_CONTENT_TYPES,
        defaultOutputModes=MarkAgent.SUPPORTED_CONTENT_TYPES,

        # Agent capability configuration
        capabilities=AgentCapabilities(),

        # Skills exposed by this agent
        skills=[skill],
    )

    # -----------------------------------------------------
    # Step 3: Create Request Handler
    # -----------------------------------------------------
    # The request handler connects the A2A server with the
    # MarkAgentExecutor that actually runs the agent logic.
    request_handler = DefaultRequestHandler(
        agent_executor=MarkAgentExecutor(),
        task_store=InMemoryTaskStore(),

        # Optional: async push notifications
        # push_notifier=InMemoryPushNotifier(httpx_client),
    )

    # -----------------------------------------------------
    # Step 4: Build the A2A Application
    # -----------------------------------------------------
    # This creates the Starlette application that will
    # serve the agent and its endpoints.
    server = A2AStarletteApplication(
        agent_card=agent_card,
        http_handler=request_handler
    )

    # -----------------------------------------------------
    # Step 5: Run the Server
    # -----------------------------------------------------
    # Launch the ASGI server using Uvicorn.
    uvicorn.run(
        server.build(),
        host=host,
        port=port
    )


# ---------------------------------------------------------
# Script Entry Point
# ---------------------------------------------------------
# Runs when this file is executed directly.
if __name__ == "__main__":
    main()