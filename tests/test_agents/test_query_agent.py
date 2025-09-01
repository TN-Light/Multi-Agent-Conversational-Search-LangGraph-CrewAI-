"""Tests for Query Agent."""

import pytest

@pytest.mark.asyncio
async def test_query_agent_basic(query_agent):
    """Test basic query agent functionality."""
    result = await query_agent.process({"query": "What is AI?"})
    
    assert "response" in result
    assert result["response"] == "This is a mock response."
    assert result["workflow_type"] == "mocked_workflow"
    assert "conversation_id" in result
