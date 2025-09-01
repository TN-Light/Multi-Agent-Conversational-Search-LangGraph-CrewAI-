"""Query analysis agent."""

from typing import Dict, Any
from .base_agent import BaseAgent

class QueryAgent(BaseAgent):
    """Agent for analyzing user queries."""
    
    def __init__(self):
        super().__init__(
            name="QueryAgent",
            description="Analyzes user queries to determine intent and strategy"
        )
    
    async def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """Analyze the user query."""
        query = input_data.get("query", "")
        
        # Simple analysis (in production, use LLM)
        analysis = {
            "original_query": query,
            "intent": self._determine_intent(query),
            "complexity": self._determine_complexity(query),
            "keywords": self._extract_keywords(query),
            "needs_graph_search": self._needs_graph_search(query)
        }
        
        return {
            "analysis": analysis,
            "confidence": 0.8
        }
    
    def _determine_intent(self, query: str) -> str:
        """Determine query intent."""
        query_lower = query.lower()
        if any(word in query_lower for word in ["what", "define", "explain"]):
            return "information_seeking"
        elif any(word in query_lower for word in ["how", "why"]):
            return "explanation"
        elif any(word in query_lower for word in ["compare", "difference", "vs"]):
            return "comparison"
        else:
            return "general"
    
    def _determine_complexity(self, query: str) -> str:
        """Determine query complexity."""
        word_count = len(query.split())
        if word_count <= 5:
            return "simple"
        elif word_count <= 15:
            return "moderate"
        else:
            return "complex"
    
    def _extract_keywords(self, query: str) -> list:
        """Extract keywords from query."""
        # Simple keyword extraction
        stop_words = {"the", "is", "at", "which", "on", "a", "an", "and", "or", "but"}
        words = [word.lower() for word in query.split() if word.lower() not in stop_words]
        return words[:10]  # Top 10 keywords
    
    def _needs_graph_search(self, query: str) -> bool:
        """Check if query needs graph search."""
        graph_indicators = ["relationship", "connection", "related", "impact", "influence"]
        return any(indicator in query.lower() for indicator in graph_indicators)
