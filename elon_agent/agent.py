"""
elon_agent/agent.py
Author: Elon Agent System
Year: 2026

This module defines the Host Agent responsible for coordinating badminton
games between multiple friend agents.

The Host Agent performs the following responsibilities:

1. Discover remote friend agents using the A2A protocol
2. Communicate with friend agents to ask their availability
3. Find a common available time
4. Check badminton court availability
5. Book a badminton court once confirmed

Architecture Overview
---------------------

User Request
      ↓
Host Agent (ElonAgent)
      ↓
Friend Agents (via A2A messaging)
      ↓
Check Court Availability Tool
      ↓
Book Court Tool
"""

import asyncio
import uuid
import httpx
import datetime
from dotenv import load_dotenv

# Google ADK Agent framework
from google.adk import Agent
from google.adk.tools.tool_context import ToolContext

# A2A (Agent-to-Agent) communication framework
from a2a.client import A2ACardResolver, A2AClient
from a2a.types import (
    AgentCard,
    MessageSendParams,
    SendMessageRequest,
    SendMessageResponse,
)

# Local tools for badminton court management
from .tools import book_badminton_court, list_court_availabilities

# Allow nested async loops (useful for notebooks or dev servers)
import nest_asyncio
nest_asyncio.apply()

# Load environment variables
load_dotenv()


class RemoteAgentConnection:
    """
    Represents a connection between the Host Agent and a remote Friend Agent.

    Each friend agent exposes an endpoint that supports A2A communication.
    This class wraps the HTTP client and A2A client used to send messages.
    """

    def __init__(self, agent_card: AgentCard, agent_url: str):
        """
        Initialize a remote connection.

        Args:
            agent_card: Metadata describing the remote agent
            agent_url: Endpoint URL where the remote agent is hosted
        """
        self.agent_card = agent_card
        self.agent_url = agent_url

        # HTTP client used for network communication
        self.http_client = httpx.AsyncClient(timeout=30)

        # A2A client used to send messages to the agent
        self.client = A2AClient(self.http_client, agent_card, url=agent_url)

    async def send_message(self, message_request: SendMessageRequest) -> SendMessageResponse:
        """
        Send a message to the connected remote agent.

        Args:
            message_request: Structured A2A message request

        Returns:
            SendMessageResponse from the remote agent
        """
        return await self.client.send_message(message_request)


class ElonAgent:
    """
    Host Agent responsible for coordinating badminton games with friends.

    Main Responsibilities
    ---------------------
    • Discover friend agents
    • Ask friends for availability
    • Find a common time slot
    • Check court availability
    • Book the badminton court
    """

    def __init__(self, remote_agent_urls):
        """
        Initialize the Host Agent.

        Args:
            remote_agent_urls: List of URLs where friend agents are running
        """
        self.remote_agent_urls = remote_agent_urls or []

        # Active connections to remote agents
        self.remote_connections = {}

        # Agent metadata (cards)
        self.cards = {}

        # Underlying ADK agent instance
        self.agent = None

    async def create_agent(self):
        """
        Create and configure the Google ADK Agent.

        Steps:
        1. Discover remote friend agents
        2. Build the host coordination agent
        3. Register communication and scheduling tools
        """

        # Load friend agents from their URLs
        await self._load_remote_agents()

        # Create the ADK agent
        self.agent = Agent(
            model="gemini-2.5-flash-lite",
            name="elon_agent",
            description="Helps coordinate badminton games with friends",
            instruction=self._get_instruction(),

            # Tools available to the agent
            tools=[
                self.send_message,             # communicate with friends
                book_badminton_court,          # book courts
                list_court_availabilities      # check court availability
            ]
        )

        return self.agent

    def _get_instruction(self):
        """
        Generate the system instruction for the Host Agent.

        The instruction dynamically includes the list of friend agents
        discovered at runtime.
        """

        friends = "\n".join([card.name for card in self.cards.values()]) or "No friends yet"

        return f"""
You are the Host Agent — a helpful coordinator who loves Badminton.

Your mission:
Organize a badminton game with your friends.

Steps to follow:
1. Ask friends for availability starting from tomorrow.
2. Identify a common available time.
3. Check badminton court availability.
4. Book a court once everyone confirms.

Friends available to coordinate with:
{friends}

Today's date:
{datetime.datetime.now()}
"""

    async def _load_remote_agents(self):
        """
        Discover and register remote friend agents.

        This method retrieves the AgentCard metadata for each remote
        agent and creates a connection object for communication.
        """

        async with httpx.AsyncClient(timeout=30) as client:
            for url in self.remote_agent_urls:
                resolver = A2ACardResolver(client, url)

                # Fetch agent metadata
                card = await resolver.get_agent_card()

                # Store connection and metadata
                self.remote_connections[card.name] = RemoteAgentConnection(card, url)
                self.cards[card.name] = card

    async def send_message(self, agent_name: str, task: str, tool_context: ToolContext):
        """
        Send a task/message to a friend agent.

        This tool allows the Host Agent to communicate with friends
        to ask about their availability.

        Args:
            agent_name: Name of the target friend agent
            task: Message to send
            tool_context: ADK tool context

        Returns:
            Response from the remote agent
        """

        connection = self.remote_connections.get(agent_name)

        if not connection:
            raise ValueError(f"No such agent: {agent_name}")

        # Unique message ID for tracking the conversation
        message_id = str(uuid.uuid4())

        # A2A message payload
        payload = {
            "message": {
                "role": "user",
                "parts": [{"type": "text", "text": task}],
                "messageId": message_id,
            }
        }

        # Build structured A2A request
        request = SendMessageRequest(
            id=message_id,
            params=MessageSendParams.model_validate(payload)
        )

        # Send the message
        response = await connection.send_message(request)

        print(f"[INFO] Sent message to {agent_name}")

        return response


async def setup():
    """
    Bootstraps the Host Agent.

    Steps:
    1. Define friend agent URLs
    2. Create the Host Agent
    3. Initialize connections to friend agents
    """

    # Friend agents running locally
    friend_urls = [
        "http://localhost:10004",
        "http://localhost:10005"
    ]

    print("🌟 Starting up the Host Agent...")

    host = ElonAgent(remote_agent_urls=friend_urls)

    # Create the AI agent
    agent = await host.create_agent()

    print("✅ Host Agent is ready to coordinate badminton games!")

    return agent


# Root agent instance used by the application
root_agent = asyncio.run(setup())