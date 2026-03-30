"""
Analysis Agent - Sorts and organizes research
"""

import ollama
from typing import Optional
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from state import ResearchState


class AnalysisAgent:
    def __init__(
        self,
        model_name: str = "glm-5:cloud",
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
    ):
        self.model_name = model_name

    def run(self, state: ResearchState) -> dict:
        search_results = state.get("search_results", [])

        if not search_results:
            return {
                "analyzed_research": "No search results to analyze.",
                "current_agent": "analysis_agent",
            }

        combined_results = "\n\n".join(search_results[:8000])

        prompt = f"""Analyze the following research results about "{state["research_topic"]}":

{combined_results}

Create a structured summary with:
1. KEY FINDINGS: Main discoveries and facts
2. THEMES: Major topics identified
3. SOURCES: Where information came from
4. GAPS: What information is missing

Be concise and factual. Do not generate random text."""

        response = ollama.chat(
            model=self.model_name,
            messages=[
                {
                    "role": "system",
                    "content": "You are a research analyst. Analyze research results and create a structured summary. Your output must be clear, organized, and factual.",
                },
                {"role": "user", "content": prompt},
            ],
        )

        return {
            "analyzed_research": response["message"]["content"],
            "current_agent": "analysis_agent",
        }
