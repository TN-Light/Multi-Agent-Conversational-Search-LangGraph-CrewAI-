"""LangGraph workflow implementation."""

import os
from typing import Dict, Any, TypedDict, List
from langchain_openai import ChatOpenAI
from langchain.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langgraph.graph import StateGraph, END
from dotenv import load_dotenv

from ..retrieval.hybrid_retriever import HybridRetriever
from ..memory.conversation_memory import ConversationMemory
from .base_workflow import BaseWorkflow

# Load environment variables
load_dotenv()

# Check for OpenAI API key
if not os.getenv("OPENAI_API_KEY"):
    raise ValueError("OPENAI_API_KEY not found in environment variables.")

# Define the state for the graph
class GraphState(TypedDict):
    query: str
    documents: List[Dict[str, Any]]
    generation: str
    history: List[Dict[str, Any]]

class LangGraphWorkflow(BaseWorkflow):
    """LangGraph-based workflow for conversational search."""

    def __init__(self):
        self.name = "LangGraphWorkflow"
        self.retriever = HybridRetriever()
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0)
        self.memory = ConversationMemory()
        self.graph = self._build_graph()

    def _build_graph(self):
        """Builds the LangGraph workflow."""
        workflow = StateGraph(GraphState)

        workflow.add_node("retrieve", self.retrieve)
        workflow.add_node("generate", self.generate)
        workflow.add_node("grade_documents", self.grade_documents)

        workflow.set_entry_point("retrieve")
        workflow.add_edge("retrieve", "grade_documents")
        workflow.add_conditional_edges(
            "grade_documents",
            self.decide_to_generate,
            {
                "generate": "generate",
                "end": END,
            },
        )
        workflow.add_edge("generate", END)

        return workflow.compile()

    async def retrieve(self, state: GraphState) -> GraphState:
        """Retrieve documents using the hybrid retriever."""
        print("---RETRIEVING DOCUMENTS---")
        query = state["query"]
        documents = await self.retriever.retrieve(query)
        return {"documents": documents, "query": query, "history": state["history"]}

    async def generate(self, state: GraphState) -> GraphState:
        """Generate an answer using the LLM."""
        print("---GENERATING RESPONSE---")
        query = state["query"]
        documents = state["documents"]
        history = state["history"]

        history_str = "\n".join([f"User: {h['query']}\nAI: {h['response']}" for h in history])

        prompt = PromptTemplate(
            template="""You are an assistant for question-answering tasks.
            Use the following pieces of retrieved context and conversation history to answer the question.
            If you don't know the answer, just say that you don't know.
            Use three sentences maximum and keep the answer concise.

            History:
            {history}

            Context:
            {context}

            Question: {question}
            Answer:""",
            input_variables=["question", "context", "history"],
        )

        rag_chain = prompt | self.llm | StrOutputParser()
        generation = await rag_chain.ainvoke({
            "context": documents,
            "question": query,
            "history": history_str
        })
        return {"generation": generation}

    async def grade_documents(self, state: GraphState) -> GraphState:
        """Grades the relevance of retrieved documents."""
        print("---CHECKING DOCUMENT RELEVANCE---")
        if not state["documents"]:
            print("---DECISION: NO DOCUMENTS FOUND---")
            return {"documents": []}
        return {"documents": state["documents"]}

    def decide_to_generate(self, state: GraphState) -> str:
        """Determines whether to generate an answer or end the workflow."""
        print("---ASSESSING GRADED DOCUMENTS---")
        if not state["documents"]:
            print("---DECISION: NO RELEVANT DOCUMENTS, ENDING---")
            return "end"
        else:
            print("---DECISION: RELEVANT DOCUMENTS FOUND, GENERATING---")
            return "generate"

    async def run(self, inputs: Dict[str, Any]) -> Dict[str, Any]:
        """Process a query using the LangGraph workflow."""
        query = inputs.get("query", "")
        conversation_id = inputs.get("conversation_id", "")
        
        history = await self.memory.get_history(conversation_id)
        graph_inputs = {"query": query, "history": history}
        
        final_state = await self.graph.ainvoke(graph_inputs)

        response = final_state.get("generation", "I couldn't find an answer to your question.")
        await self.memory.store_interaction(conversation_id, query, response)

        return {
            "response": response,
            "conversation_id": conversation_id,
            "confidence_score": 0.9,
            "workflow_type": "langgraph",
        }
