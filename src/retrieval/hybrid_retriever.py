"""Hybrid retrieval system."""

from typing import List, Dict, Any
from rank_bm25 import BM25Okapi

class HybridRetriever:
    """
    A basic hybrid retriever using BM25 for keyword search.
    In a real application, this would be expanded to include vector and graph search.
    """

    def __init__(self):
        self.name = "HybridRetriever"
        # Sample documents for the retriever
        self.documents = [
            "Artificial intelligence (AI) is intelligence demonstrated by machines, as opposed to the natural intelligence displayed by humans and animals.",
            "LangGraph is a library for building stateful, multi-actor applications with LLMs.",
            "CrewAI is a framework for orchestrating role-playing, autonomous AI agents.",
            "A hybrid retrieval system combines multiple retrieval methods, such as keyword-based search and vector search.",
            "The capital of France is Paris.",
            "The mitochondria is the powerhouse of the cell."
        ]
        self.tokenized_corpus = [doc.split(" ") for doc in self.documents]
        self.bm25 = BM25Okapi(self.tokenized_corpus)

    async def retrieve(self, query: str, top_k: int = 3) -> List[Dict[str, Any]]:
        """Retrieve relevant documents using BM25."""
        tokenized_query = query.split(" ")
        doc_scores = self.bm25.get_scores(tokenized_query)

        # Get the top-k documents
        top_n_indices = sorted(range(len(doc_scores)), key=lambda i: doc_scores[i], reverse=True)[:top_k]

        results = [
            {
                "content": self.documents[i],
                "score": doc_scores[i],
                "source": f"doc_{i}",
                "type": "keyword"
            }
            for i in top_n_indices if doc_scores[i] > 0
        ]

        return results
