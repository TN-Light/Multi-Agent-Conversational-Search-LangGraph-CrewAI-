"""Tests for the CrewAI workflow."""

import pytest
from unittest.mock import patch

from src.workflows.crewai_workflow import CrewAIWorkflow

@pytest.mark.asyncio
@patch('src.workflows.crewai_workflow.Crew')
async def test_crewai_workflow(MockCrew):
    """Test the CrewAI workflow."""

    # 1. Setup Mock
    # Mock the kickoff method to return a predictable result
    mock_crew_instance = MockCrew.return_value
    mock_crew_instance.kickoff.return_value = "This is a mock CrewAI response."

    # 2. Initialize and run workflow
    workflow = CrewAIWorkflow()
    inputs = {"query": "What is CrewAI?", "conversation_id": "test_conv_crew_123"}
    result = await workflow.run(inputs)

    # 3. Assertions
    assert "response" in result
    assert result["response"] == "This is a mock CrewAI response."
    assert result["workflow_type"] == "crewai"

    # Check that a crew was created and kickoff was called
    MockCrew.assert_called_once()
    mock_crew_instance.kickoff.assert_called_once()
