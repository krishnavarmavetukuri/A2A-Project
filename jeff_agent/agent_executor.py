"""
Jeff Agent Executor
-------------------
This module connects the A2A server request lifecycle with JeffAgent.

The executor is responsible for:
1. Receiving incoming requests from the A2A server
2. Extracting the user query
3. Calling the JeffAgent logic
4. Returning the result as artifacts

Author: Your Name
Year: 2026
"""

# ---------------------------------------------------------
# A2A Agent Execution Framework
# ---------------------------------------------------------
# Base class used to implement custom agent execution logic.
from a2a.server.agent_execution import AgentExecutor

# Context object containing request metadata and task details.
from a2a.server.agent_execution.context import RequestContext

# Event queue used for streaming task updates back to clients.
from a2a.server.events.event_queue import EventQueue

# Utility for managing task lifecycle updates.
from a2a.server.tasks import TaskUpdater

# Types used to structure the agent's response output.
from a2a.types import Part, TextPart

# Local agent implementation that performs the reasoning.
from agent import JeffAgent


class JeffAgentExecutor(AgentExecutor):
    """
    Executes JeffAgent inside the A2A request lifecycle.

    This class acts as a bridge between:
    - the A2A server infrastructure
    - the actual JeffAgent logic.
    """

    def __init__(self):
        """
        Initialize the executor and create an instance
        of the JeffAgent that will handle user queries.
        """
        self.agent = JeffAgent()

    async def execute(self, context: RequestContext, event_queue: EventQueue):
        """
        Main execution method triggered when a request arrives.

        Steps
        -----
        1. Create a TaskUpdater to manage progress updates
        2. Submit a task if it does not already exist
        3. Extract user input
        4. Call JeffAgent to process the query
        5. Return the result as a structured artifact
        """

        # ---------------------------------------------------------
        # Step 1: Create a TaskUpdater
        # ---------------------------------------------------------
        # TaskUpdater helps track task lifecycle:
        # submit -> start_work -> add_artifact -> complete
        updater = TaskUpdater(
            event_queue,
            context.task_id,
            context.context_id
        )

        # ---------------------------------------------------------
        # Step 2: Submit the task if it's a new request
        # ---------------------------------------------------------
        if not context.current_task:
            await updater.submit()

        # Mark task as currently running
        await updater.start_work()

        # ---------------------------------------------------------
        # Step 3: Extract User Query
        # ---------------------------------------------------------
        # Retrieves the user message from the request payload.
        query = context.get_user_input()

        # Context ID helps maintain conversation continuity.
        context_id = context.context_id

        # ---------------------------------------------------------
        # Step 4: Call JeffAgent to Generate Response
        # ---------------------------------------------------------
        response = await self.agent.get_response(
            query=query,
            context_id=context_id
        )

        # ---------------------------------------------------------
        # Step 5: Convert Response to A2A Artifact Format
        # ---------------------------------------------------------
        # A2A responses are structured as Parts.
        # Here we create a simple text response.
        parts = [
            Part(
                root=TextPart(
                    text=response["content"]
                )
            )
        ]

        # Add the result artifact to the task
        await updater.add_artifact(
            parts,
            name="scheduling_result"
        )

        # ---------------------------------------------------------
        # Step 6: Mark Task as Completed
        # ---------------------------------------------------------
        await updater.complete()

    async def cancel(self, context: RequestContext, event_queue: EventQueue):
        """
        Optional cancellation handler.

        This method is triggered if a client requests to cancel
        an active task.

        Currently not implemented.
        """
        return