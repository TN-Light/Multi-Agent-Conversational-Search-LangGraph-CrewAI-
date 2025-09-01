"""Base agent class for the multi-agent system."""

import asyncio
import logging
from abc import ABC, abstractmethod
from typing import Dict, Any, Optional
from datetime import datetime

logger = logging.getLogger(__name__)

class BaseAgent(ABC):
    """Abstract base class for all agents."""
    
    def __init__(self, name: str, description: str):
        self.name = name
        self.description = description
        self.execution_history = []
    
    @abstractmethod
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Execute the agent's core functionality."""
        pass
    
    async def process(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Process input with error handling and logging."""
        start_time = datetime.now()
        
        try:
            logger.info(f"Agent {self.name} starting execution")
            result = await self.execute(input_data)
            
            execution_time = (datetime.now() - start_time).total_seconds()
            
            # Store execution history
            self.execution_history.append({
                "timestamp": start_time,
                "execution_time": execution_time,
                "success": True,
                "input_size": len(str(input_data))
            })
            
            logger.info(f"Agent {self.name} completed in {execution_time:.2f}s")
            return result
            
        except Exception as e:
            execution_time = (datetime.now() - start_time).total_seconds()
            logger.error(f"Agent {self.name} failed: {e}")
            
            self.execution_history.append({
                "timestamp": start_time,
                "execution_time": execution_time,
                "success": False,
                "error": str(e)
            })
            
            raise
