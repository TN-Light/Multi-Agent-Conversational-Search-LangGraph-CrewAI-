"""Base class for all workflows."""

from abc import ABC, abstractmethod
from typing import Dict, Any

class BaseWorkflow(ABC):
    """Abstract base class for all workflows."""

    @abstractmethod
    async def run(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run the workflow with the given inputs.

        Args:
            inputs: A dictionary of inputs for the workflow.

        Returns:
            A dictionary of outputs from the workflow.
        """
        pass
