"""Tests for Query Agent."""

import pytest

@pytest.mark.asyncio
async def test_query_agent_basic(query_agent):
    """Test basic query agent functionality."""
    result = await query_agent.process({"query": "What is AI?"})
    
    assert "analysis" in result
    assert result["analysis"]["original_query"] == "What is AI?"
    assert result["analysis"]["intent"] == "information_seeking"
    assert result["confidence"] > 0

@pytest.mark.asyncio
async def test_query_complexity(query_agent):
    """Test query complexity detection."""
    # Simple query
    result = await query_agent.process({"query": "What is AI?"})
    assert result["analysis"]["complexity"] == "simple"
    
    # Complex query  
    complex_query = "Analyze the long-term societal implications of artificial general intelligence development"
    result = await query_agent.process({"query": complex_query})
    assert result["analysis"]["complexity"] == "complex"
