"""
Writer Agent - Writes paper based on markdown template
"""

import ollama
from typing import Optional
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from state import ResearchState


class WriterAgent:
    def __init__(
        self,
        model_name: str = "glm-5:cloud",
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
    ):
        self.model_name = model_name
        self.template_path = (
            Path(__file__).parent.parent.parent / "templates" / "paper_template.md"
        )
        self.template = self._load_template()

    def _load_template(self) -> str:
        try:
            with open(self.template_path, "r", encoding="utf-8") as f:
                return f.read()
        except FileNotFoundError:
            return self._default_template()

    def _default_template(self) -> str:
        return """# {title}

## Abstract
Comprehensive summary of the research (150-300 words).

## 1. Introduction
Background, problem statement, objectives, and scope.

## 2. Literature Review
Comprehensive review with in-text citations (Author, Year).

## 3. Methodology
Research design, data sources, search strategy, inclusion/exclusion criteria, and analysis methods.

## 4. Results
Key findings with quantitative comparisons and evidence.

## 5. Discussion
Interpretation, comparison with literature, implications, and limitations.

## 6. Conclusion
Summary, conclusions, and recommendations.

## 7. References
APA 7th Edition formatted references."""

    def run(self, state: ResearchState) -> dict:
        topic = state["research_topic"]
        analyzed_research = state.get("analyzed_research", "")[:8000]
        supervisor_feedback = state.get("supervisor_feedback", "")
        iteration = state.get("iterations", 0)

        revision_note = ""
        if supervisor_feedback and iteration > 0:
            revision_note = f"""

**REVISION REQUIREMENTS - Address ALL of these:**
{supervisor_feedback}

You MUST:
1. Complete ALL sections (Methodology, Results, Discussion, Conclusion, References)
2. Include in-text citations in APA format: (Author, Year)
3. Add a properly formatted References section
4. Specify the research design type (systematic review, meta-analysis, narrative review)
5. Address limitations thoroughly - do NOT skip this
6. Include quantitative comparisons where applicable (tables, statistics)
7. Ensure ALL claims are supported by cited evidence
8. Remove any "Research Summary" notes sections
9. Expand the Literature Review with specific study details"""

        prompt = f"""You are writing a formal scientific research paper on: {topic}

RESEARCH MATERIALS TO USE:
{analyzed_research}
{revision_note}

STRICT REQUIREMENTS:
1. Follow the template structure EXACTLY
2. Every factual claim MUST have an in-text citation in APA format: (Author, Year)
3. All sources mentioned MUST appear in the References section in APA 7th Edition format
4. Include QUANTITATIVE data where available (statistics, percentages, comparisons)
5. Address LIMITATIONS thoroughly - this is critical
6. Specify research design type clearly in Methodology
7. Do NOT include placeholder text like "[Add...]"

TEMPLATE TO FOLLOW:
{self.template}

Write the COMPLETE paper now with real content, proper citations, and proper formatting. Start with the title as a main heading."""

        response = ollama.chat(
            model=self.model_name,
            messages=[
                {
                    "role": "system",
                    "content": """You are an expert academic research writer. You MUST:
- Write complete, publication-ready content (no placeholders)
- Use APA 7th Edition citation format for ALL in-text citations: (Author, Year)
- Include a properly formatted References section
- Address limitations and exceptions thoroughly
- Include quantitative comparisons with specific numbers
- Support EVERY claim with cited evidence
- Specify research design type clearly (systematic review, meta-analysis, narrative review, etc.)
- Remove any "Research Summary" or "Notes" sections""",
                },
                {"role": "user", "content": prompt},
            ],
        )

        return {
            "paper_content": response["message"]["content"],
            "current_agent": "writer_agent",
        }
