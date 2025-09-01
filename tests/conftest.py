"""Pytest configuration."""

import pytest
import asyncio
from pathlib import Path
import sys

# Add src to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

@pytest.fixture(scope="session")
def event_loop():
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()

@pytest.fixture
async def query_agent():
    from src.agents.query_agent import QueryAgent
    return QueryAgent()
