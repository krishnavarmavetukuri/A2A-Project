"""
Mark Agent Executor
-------------------
This module connects the A2A server request lifecycle with MarkAgent.

The executor is responsible for:
1. Receiving incoming requests from the A2A server
2. Extracting the user's question
3. Calling the MarkAgent logic
4. Returning the result as an artifact to the client

Author: Your Name
Year: 2026
"""

# ---------------------------------------------------------
# A2A Agent Execution Framework
# ---------------------------------------------------------
# Base class used to implement custom agent execution logic.
from a2a.server.agent_execution import AgentExecutor

# Context object containing request metadata and task information.
from a2a.server.agent_execution.context import RequestContext

# Event queue used to stream updates about task progress.
from a2a.server.events.event_queue import EventQueue


# ---------------------------------------------------------
# Task Management Utilities
# ---------------------------------------------------------
# TaskUpdater manages task lifecycle updates such as:
# submit -> start_work -> add_artifact -> complete
from a2a.server.tasks import TaskUpdater


# ---------------------------------------------------------
# Local Agent Logic
# ---------------------------------------------------------
# MarkAgent contains the AI reasoning logic.
from agent import MarkAgent


# ---------------------------------------------------------
# A2A Response Types
# ---------------------------------------------------------
# Responses must be returned as structured "Parts".
from a2a.types import Part, TextPart


# =========================================================
# Mark Agent Executor Implementation
# =========================================================
class MarkAgentExecutor(AgentExecutor):
    """
    Executes MarkAgent within the A2A request lifecycle.

    This executor acts as the bridge between:
    - the A2A server infrastructure
    - the MarkAgent AI logic
    """

    def __init__(self):
        """
        Initialize the executor and create an instance
        of MarkAgent that will handle incoming queries.
        """
        self.agent = MarkAgent()

    async def execute(self, context: RequestContext, event_queue: EventQueue):
        """
        Main execution method triggered when a request arrives.

        Steps
        -----
        1. Create a TaskUpdater to track task progress
        2. Submit a task if this is a new request
        3. Extract the user query
        4. Send the query to MarkAgent
        5. Return the response as an artifact
        """

        # -----------------------------------------------------
        # Step 1: Create TaskUpdater
        # -----------------------------------------------------
        updater = TaskUpdater(
            event_queue,
            context.task_id,
            context.context_id
        )

        # -----------------------------------------------------
        # Step 2: Submit Task if New
        # -----------------------------------------------------
        # If the task does not exist yet, create it.
        if not context.current_task:
            await updater.submit()

        # Mark the task as currently running.
        await updater.start_work()

        # -----------------------------------------------------
        # Step 3: Extract User Query
        # -----------------------------------------------------
        # Retrieves the user's message from the request payload.
        query = context.get_user_input()

        # -----------------------------------------------------
        # Step 4: Call MarkAgent
        # -----------------------------------------------------
        # MarkAgent processes the query and generates a response.
        response = await self.agent.invoke(
            user_question=query
        )

        # -----------------------------------------------------
        # Step 5: Convert Response to A2A Artifact
        # -----------------------------------------------------
        # A2A responses must be returned as structured Parts.
        parts = [
            Part(
                root=TextPart(
                    text=response
                )
            )
        ]

        # Attach the response artifact to the task.
        await updater.add_artifact(
            parts,
            name="scheduling_result"
        )

        # -----------------------------------------------------
        # Step 6: Mark Task as Completed
        # -----------------------------------------------------
        await updater.complete()

    async def cancel(self, context: RequestContext, event_queue: EventQueue):
        """
        Optional cancellation handler.

        This method is triggered if a client requests to cancel
        an active task.

        Currently not implemented.
        """
        return