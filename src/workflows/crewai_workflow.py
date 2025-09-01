"""CrewAI workflow implementation."""

from crewai import Agent, Task, Crew
from crewai.process import Process
from .base_workflow import BaseWorkflow

class CrewAIWorkflow(BaseWorkflow):
    """CrewAI-based workflow for conversational search."""

    def __init__(self):
        self.name = "CrewAIWorkflow"

    def create_crew(self, query: str) -> Crew:
        """Creates a CrewAI crew to process the query."""

        researcher = Agent(
            role="Researcher",
            goal=f"Research the topic: {query}",
            backstory="You are an expert researcher, skilled at finding and synthesizing information.",
            verbose=True,
            allow_delegation=False,
        )

        writer = Agent(
            role="Writer",
            goal="Write a concise summary of the research findings.",
            backstory="You are an expert writer, skilled at creating clear and concise summaries.",
            verbose=True,
            allow_delegation=False,
        )

        research_task = Task(
            description=f"Find and analyze information about {query}.",
            agent=researcher,
            expected_output="A comprehensive summary of the research findings.",
        )

        write_task = Task(
            description="Summarize the findings from the research.",
            agent=writer,
            expected_output="A concise, easy-to-read summary of the research.",
        )

        return Crew(
            agents=[researcher, writer],
            tasks=[research_task, write_task],
            process=Process.sequential,
        )

    async def run(self, inputs: dict) -> dict:
        """Process a query using the CrewAI workflow."""
        query = inputs.get("query", "")
        conversation_id = inputs.get("conversation_id", "")
        
        crew = self.create_crew(query)
        result = crew.kickoff()
        
        return {
            "response": result,
            "conversation_id": conversation_id,
            "confidence_score": 0.85,  # Placeholder
            "workflow_type": "crewai",
        }
