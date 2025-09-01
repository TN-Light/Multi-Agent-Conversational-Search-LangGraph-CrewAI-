"""Pytest configuration."""

import pytest
import asyncio
from pathlib import Path
import sys
from unittest.mock import AsyncMock

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
def query_agent(mocker):
    from src.agents.query_agent import QueryAgent

    # Create a mock workflow object
    mock_workflow = AsyncMock()
    mock_workflow.run.return_value = {
        "response": "This is a mock response.",
        "conversation_id": "mock_conv_id",
        "confidence_score": 0.9,
        "workflow_type": "mocked_workflow",
    }

    # Mock the factory to return our mock workflow
    mocker.patch("src.agents.query_agent.get_workflow", return_value=mock_workflow)

    # The QueryAgent will now be created with the mocked workflow
    return QueryAgent()
