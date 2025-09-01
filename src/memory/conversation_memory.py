"""Conversation memory management."""

from typing import Dict, Any, List
import json

class ConversationMemory:
    """Manages conversation history and context."""
    
    def __init__(self):
        self.conversations = {}
    
    async def store_interaction(self, conversation_id: str, query: str, response: str):
        """Store a query-response interaction."""
        if conversation_id not in self.conversations:
            self.conversations[conversation_id] = []
        
        self.conversations[conversation_id].append({
            "query": query,
            "response": response,
            "timestamp": "2025-09-01T18:50:00Z"
        })
    
    async def get_history(self, conversation_id: str) -> List[Dict[str, Any]]:
        """Get conversation history."""
        return self.conversations.get(conversation_id, [])
