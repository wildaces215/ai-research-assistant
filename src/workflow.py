"""
LangGraph Workflow for Research Assistant
"""

from typing import Literal, Optional
from langgraph.graph import StateGraph, END
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from state import ResearchState
from agents.research_agent import ResearchAgent
from agents.analysis_agent import AnalysisAgent
from agents.writer_agent import WriterAgent
from agents.supervisor_agent import SupervisorAgent


class ResearchWorkflow:
    def __init__(
        self,
        model_name: str = "glm-5:cloud",
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        offline: bool = False,
    ):
        self.model_name = model_name
        self.offline = offline

        self.research_agent = ResearchAgent(model_name, offline=offline)
        self.analysis_agent = AnalysisAgent(model_name)
        self.writer_agent = WriterAgent(model_name)
        self.supervisor_agent = SupervisorAgent(model_name)

        self.graph = self._build_graph()

    def _build_graph(self) -> StateGraph:
        workflow = StateGraph(ResearchState)

        workflow.add_node("research", self.research_agent.run)
        workflow.add_node("analyze", self.analysis_agent.run)
        workflow.add_node("write", self.writer_agent.run)
        workflow.add_node("supervise", self.supervisor_agent.run)

        workflow.set_entry_point("research")

        workflow.add_edge("research", "analyze")
        workflow.add_edge("analyze", "write")
        workflow.add_edge("write", "supervise")

        workflow.add_conditional_edges(
            "supervise", self._should_continue, {"continue": "write", "finish": END}
        )

        return workflow.compile()

    def _should_continue(self, state: ResearchState) -> Literal["continue", "finish"]:
        if state.get("approved", False):
            return "finish"

        iterations = state.get("iterations", 0)
        max_iterations = state.get("max_iterations", 3)

        if iterations >= max_iterations:
            return "finish"

        return "continue"

    def run(self, topic: str) -> ResearchState:
        initial_state: ResearchState = {
            "research_topic": topic,
            "search_results": [],
            "analyzed_research": "",
            "paper_content": "",
            "markdown_output": "",
            "latex_output": "",
            "iterations": 0,
            "max_iterations": 3,
            "supervisor_feedback": "",
            "current_agent": "",
            "approved": False,
        }

        return self.graph.invoke(initial_state)
