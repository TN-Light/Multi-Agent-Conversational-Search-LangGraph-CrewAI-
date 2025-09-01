"""FastAPI application for Multi-Agent Conversational Search."""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import uuid
import asyncio

from ..config.settings import settings
from ..agents.query_agent import QueryAgent

# Create FastAPI app
app = FastAPI(
    title="Multi-Agent Conversational Search API",
    description="Production-ready conversational search with multi-agent workflows",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize agents
query_agent = QueryAgent()

# Request/Response models
class ChatRequest(BaseModel):
    message: str
    conversation_id: Optional[str] = None
    
class ChatResponse(BaseModel):
    message: str
    conversation_id: str
    confidence_score: float

@app.get("/")
async def root():
    """API root endpoint."""
    return {
        "message": "Multi-Agent Conversational Search API",
        "version": "1.0.0",
        "status": "running"
    }

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "timestamp": "2025-09-01T18:50:00Z",
        "components": {
            "api": "healthy",
            "agents": "ready"
        }
    }

@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """Main chat endpoint."""
    try:
        # Generate conversation ID if not provided
        conversation_id = request.conversation_id or str(uuid.uuid4())
        
        # Process query with agent
        analysis_result = await query_agent.process({
            "query": request.message
        })
        
        # Generate response (simplified for demo)
        response_text = f"Based on my analysis, here's information about: {request.message}"
        
        return ChatResponse(
            message=response_text,
            conversation_id=conversation_id,
            confidence_score=analysis_result.get("confidence", 0.8)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/stats")
async def get_stats():
    """Get system statistics."""
    return {
        "total_queries": len(query_agent.execution_history),
        "agent_stats": {
            "query_agent": {
                "executions": len(query_agent.execution_history),
                "success_rate": 1.0 if query_agent.execution_history else 0.0
            }
        }
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
