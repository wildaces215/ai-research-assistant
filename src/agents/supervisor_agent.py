"""
Supervisor Agent - Oversees all agents and provides corrections
"""

import ollama
from typing import Optional
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))
from state import ResearchState


class SupervisorAgent:
    def __init__(
        self,
        model_name: str = "glm-5:cloud",
        base_url: Optional[str] = None,
        api_key: Optional[str] = None,
    ):
        self.model_name = model_name

    def run(self, state: ResearchState) -> dict:
        topic = state["research_topic"]
        paper_content = state.get("paper_content", "")[:6000]
        analyzed_research = state.get("analyzed_research", "")[:2000]
        iterations = state.get("iterations", 0)
        max_iterations = state.get("max_iterations", 3)

        prompt = f"""You are a strict academic paper reviewer. Review this research paper on "{topic}" and provide detailed feedback.

PAPER CONTENT:
{paper_content}

RESEARCH SOURCES USED:
{analyzed_research}
Iteration: {iterations}/{max_iterations}

Evaluate the paper against these CRITICAL criteria:

1. **COMPLETE SECTIONS**: Does it have ALL sections?
   - Abstract (150-300 words)
   - Introduction with background, problem statement, objectives
   - Literature Review with specific study details
   - Methodology (specifying research design type)
   - Results with quantitative data
   - Discussion with interpretation and comparison to literature
   - Conclusion
   - References in APA format

2. **CITATIONS**: 
   - Are ALL factual claims supported by in-text citations: (Author, Year)?
   - Is there a properly formatted References section?
   - Are citations in APA 7th Edition format?

3. **LIMITATIONS**:
   - Is the Limitations section thorough and honest?
   - Does it address study design limitations?
   - Does it address generalizability concerns?
   - Does it note exceptions and special cases?

4. **QUANTITATIVE DATA**:
   - Are there specific numbers, percentages, or statistics?
   - Are quantitative comparisons included in tables or text?

5. **RESEARCH DESIGN**:
   - Is the research design type clearly specified?
   - (systematic review, meta-analysis, narrative review, etc.)

6. **CONTENT QUALITY**:
   - Are claims supported by evidence?
   - Is the literature review detailed with specific studies?
   - Is the "Research Summary" notes section REMOVED?

Use this EXACT response format:

QUALITY_SCORE: [1-10]
MISSING_SECTIONS: [List ANY missing sections or "None"]
CITATION_ISSUES: [List citation problems or "None"]
LIMITATIONS_ADEQUACY: [Assess if limitations are thorough - "Adequate" or "Needs Improvement: [details]"]
QUANTITATIVE_DATA: [Present/Absendent - specific issues]
RESEARCH DESIGN_SPECIFIED: [Yes/No - if No, what's missing]
SPECIFIC_IMPROVEMENTS:
[List numbered actionable items]
DECISION: [APPROVE only if score >= 8 AND all criteria met, otherwise REVISE]"""

        response = ollama.chat(
            model=self.model_name,
            messages=[
                {
                    "role": "system",
                    "content": "You are a meticulous academic paper reviewer providing specific, actionable feedback. Be thorough and critical.",
                },
                {"role": "user", "content": prompt},
            ],
        )

        content = response["message"]["content"]
        content_upper = content.upper()

        # More stringent approval criteria
        approved = (
            "DECISION: APPROVE" in content_upper
            and "QUALITY_SCORE:" in content_upper
            and any(score in content_upper for score in ["8", "9", "1"])
            and "MISSING_SECTIONS: NONE" in content_upper
            and "CITATION_ISSUES: NONE" in content_upper
        )

        # Always require revision unless truly excellent
        if iterations < 1:
            approved = False

        # Force approval after max iterations
        if iterations >= max_iterations - 1:
            approved = True

        return {
            "supervisor_feedback": content,
            "approved": approved,
            "iterations": iterations + 1,
            "current_agent": "supervisor_agent",
        }
