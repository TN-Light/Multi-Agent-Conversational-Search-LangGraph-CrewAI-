"""Custom exceptions for the system."""

class MultiAgentSearchException(Exception):
    """Base exception for the multi-agent search system."""
    pass

class AgentExecutionError(MultiAgentSearchException):
    """Raised when an agent fails to execute."""
    pass

class RetrievalError(MultiAgentSearchException):
    """Raised when retrieval fails."""
    pass
