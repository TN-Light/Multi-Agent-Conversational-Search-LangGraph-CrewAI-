"""Factory for creating workflow instances."""

import os
from .langgraph_workflow import LangGraphWorkflow
from .crewai_workflow import CrewAIWorkflow
from .base_workflow import BaseWorkflow

def get_workflow() -> BaseWorkflow:
    """
    Get the workflow instance based on the WORKFLOW_TYPE environment variable.

    Returns:
        An instance of the selected workflow.
    """
    workflow_type = os.getenv("WORKFLOW_TYPE", "langgraph")

    if workflow_type == "crewai":
        return CrewAIWorkflow()
    elif workflow_type == "langgraph":
        return LangGraphWorkflow()
    else:
        raise ValueError(f"Unknown workflow type: {workflow_type}")
