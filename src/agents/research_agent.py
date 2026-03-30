"""
Research Agent - Searches internet and free databases (or uses offline mode)
"""

import ollama
from typing import List, Optional
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from state import ResearchState
from tools.search_tools import get_search_tools


class ResearchAgent:
    def __init__(
        self,
        model_name: str = "glm-5:cloud",
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
        offline: bool = False,
    ):
        self.model_name = model_name
        self.offline = offline
        self.tools = get_search_tools()

    def search_topic(self, topic: str) -> List[str]:
        if self.offline:
            return []

        results = []

        for tool in self.tools:
            try:
                print(f"  Searching {tool.name}...")
                result = tool.invoke(topic)
                results.append(f"--- {tool.name} results ---\n{result}")
                print(f"    ✓ {tool.name} complete")
            except Exception as e:
                error_msg = str(e)[:500]
                results.append(f"--- {tool.name} error ---\n{error_msg}")
                print(f"    ✗ {tool.name} error: {error_msg[:100]}")

        return results

    def generate_search_queries(self, topic: str) -> List[str]:
        prompt = f"""Generate 3-5 specific search queries for researching: "{topic}"

Output format:
1. [first query]
2. [second query]
3. [third query]

Queries:"""

        response = ollama.chat(
            model=self.model_name,
            messages=[
                {"role": "system", "content": "You are a search query generator."},
                {"role": "user", "content": prompt},
            ],
        )

        queries = []
        for line in response["message"]["content"].strip().split("\n"):
            line = line.strip()
            if line and (
                line[0].isdigit() or line.startswith("-") or line.startswith("*")
            ):
                parts = line.split(".", 1)
                if len(parts) > 1:
                    query = parts[1].strip().strip("[]").strip()
                else:
                    query = line.lstrip("0123456789.-* ").strip("[]").strip()
                if query and len(query) > 3:
                    queries.append(query)

        return queries[:5] if queries else [topic]

    def generate_offline_research(self, topic: str) -> str:
        """Generate research content directly from LLM when offline"""
        prompt = f"""You are a research assistant. Provide comprehensive information about: "{topic}"

Include the following sections:
1. OVERVIEW: A brief introduction and definition
2. KEY CONCEPTS: Main ideas and terminology
3. CURRENT STATE: Recent developments and status
4. IMPORTANT FACTORS: Key considerations and variables
5. BENEFITS: Positive aspects and advantages
6. CHALLENGES: Limitations and difficulties
7. RECOMMENDATIONS: Practical suggestions and best practices
8. CONCLUSIONS: Summary and key takeaways

Be detailed, factual, and well-structured."""

        response = ollama.chat(
            model=self.model_name,
            messages=[
                {
                    "role": "system",
                    "content": "You are an expert research assistant. Provide comprehensive, accurate, and well-organized information.",
                },
                {"role": "user", "content": prompt},
            ],
        )

        return response["message"]["content"]

    def run(self, state: ResearchState) -> dict:
        topic = state["research_topic"]

        if self.offline:
            print(f"\n[OFFLINE MODE] Generating research for: {topic}")
            research_content = self.generate_offline_research(topic)
            return {
                "search_results": [f"--- Offline Research ---\n{research_content}"],
                "current_agent": "research_agent",
            }

        queries = self.generate_search_queries(topic)
        print(f"  Generated {len(queries)} search queries")

        all_results = []
        for i, query in enumerate(queries[:5], 1):
            print(f"\n  Query {i}/{min(len(queries), 5)}: {query[:50]}...")
            results = self.search_topic(query)
            all_results.extend(results)

        return {"search_results": all_results, "current_agent": "research_agent"}
