"""Tests for the Hybrid Retriever."""

import pytest
from unittest.mock import MagicMock, patch

from src.retrieval.hybrid_retriever import HybridRetriever

@pytest.fixture
def mock_clients(mocker):
    """Fixture to mock all external clients."""
    mocker.patch("sentence_transformers.SentenceTransformer")
    mocker.patch("chromadb.Client")
    mocker.patch("neo4j.GraphDatabase.driver")

def test_hybrid_retriever_init(mock_clients):
    """Test the initialization of the HybridRetriever."""
    retriever = HybridRetriever()
    assert retriever is not None
    assert retriever.name == "HybridRetriever"

@pytest.mark.asyncio
async def test_retrieve_combines_results(mocker, mock_clients):
    """Test that the retrieve method combines results from all searchers."""

    # Mock the individual search methods to return predictable results
    mocker.patch(
        "src.retrieval.hybrid_retriever.HybridRetriever._keyword_search",
        return_value=[{"content": "doc1", "score": 0.8, "source": "s1", "type": "keyword"}]
    )
    mocker.patch(
        "src.retrieval.hybrid_retriever.HybridRetriever._vector_search",
        return_value=[{"content": "doc2", "score": 0.9, "source": "s2", "type": "vector"}]
    )
    mocker.patch(
        "src.retrieval.hybrid_retriever.HybridRetriever._graph_search",
        return_value=[{"content": "doc3", "score": 1.0, "source": "s3", "type": "graph"}]
    )
    mocker.patch(
        "src.retrieval.hybrid_retriever.HybridRetriever._normalize_scores",
        side_effect=lambda x: x  # Pass through scores without changing them
    )

    retriever = HybridRetriever()
    results = await retriever.retrieve("test query")

    assert len(results) == 3
    # Check that the results are sorted by score (descending)
    assert results[0]["content"] == "doc2" # (0.9 * 0.4) = 0.36
    assert results[1]["content"] == "doc1" # (0.8 * 0.4) = 0.32
    assert results[2]["content"] == "doc3" # (1.0 * 0.2) = 0.2
