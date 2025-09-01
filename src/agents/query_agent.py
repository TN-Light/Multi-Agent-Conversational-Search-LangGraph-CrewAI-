"""Query analysis agent that routes queries to the appropriate workflow."""

from typing import Dict, Any
import uuid
from .base_agent import BaseAgent
from ..workflows.factory import get_workflow

class QueryAgent(BaseAgent):
    """Agent for analyzing user queries and routing them to a workflow."""

    def __init__(self, workflow=None):
        super().__init__(
            name="QueryAgent",
            description="Analyzes user queries and routes them to a workflow."
        )
        self.workflow = workflow or get_workflow()
        self.execution_history = []

    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Processes the user query by invoking the selected workflow.
        """
        query = input_data.get("query", "")
        conversation_id = input_data.get("conversation_id", str(uuid.uuid4()))

        # Log the execution
        self.execution_history.append({"query": query, "conversation_id": conversation_id})
        
        inputs = {"query": query, "conversation_id": conversation_id}
        result = await self.workflow.run(inputs)

        return result
