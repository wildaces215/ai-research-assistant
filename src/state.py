from typing import TypedDict, List, Annotated
import operator


class ResearchState(TypedDict):
    research_topic: str
    search_results: Annotated[List[str], operator.add]
    analyzed_research: str
    paper_content: str
    markdown_output: str
    latex_output: str
    iterations: int
    max_iterations: int
    supervisor_feedback: str
    current_agent: str
    approved: bool
