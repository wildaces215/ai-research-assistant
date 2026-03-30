"""
Research Assistant - Multi-Agent Research Paper Writer
Main Entry Point
"""

import argparse
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).parent))
from src.workflow import ResearchWorkflow
from src.output_formatter import OutputFormatter
from src.state import ResearchState
from src.ollama_config import OllamaConfig, check_and_setup_ollama


def main():
    parser = argparse.ArgumentParser(
        description="Research Assistant - Multi-Agent Research Paper Writer"
    )
    parser.add_argument(
        "--topic", "-t", type=str, required=True, help="Research topic to investigate"
    )
    parser.add_argument(
        "--model",
        "-m",
        type=str,
        default="glm-5:cloud",
        help="LLM model to use (default: glm-5:cloud)",
    )
    parser.add_argument(
        "--ollama-host",
        "-H",
        type=str,
        default=None,
        help="Ollama host URL (default: http://localhost:11434 or Ollama Cloud)",
    )
    parser.add_argument(
        "--api-key",
        "-k",
        type=str,
        default=None,
        help="Ollama Cloud API key (or set OLLAMA_API_KEY env var)",
    )
    parser.add_argument(
        "--output",
        "-o",
        type=str,
        default="output",
        help="Output directory (default: output)",
    )
    parser.add_argument(
        "--max-iterations",
        "-i",
        type=int,
        default=3,
        help="Maximum revision iterations (default: 3)",
    )
    parser.add_argument(
        "--skip-pull",
        action="store_true",
        help="Skip automatic model pulling if not available",
    )
    parser.add_argument(
        "--status",
        action="store_true",
        help="Print Ollama status and exit",
    )
    parser.add_argument(
        "--offline",
        action="store_true",
        help="Run in offline mode (skip web searches, use LLM only)",
    )

    args = parser.parse_args()

    if args.status:
        config = OllamaConfig(
            model=args.model, host=args.ollama_host, api_key=args.api_key
        )
        config.print_status()
        return

    print(f"\n{'=' * 60}")
    print(f"Research Assistant - Multi-Agent Research Paper Writer")
    print(f"{'=' * 60}")
    print(f"Topic: {args.topic}")
    print(f"Model: {args.model}")
    print(f"Max Iterations: {args.max_iterations}")
    print(f"Offline Mode: {args.offline}")
    print(f"{'=' * 60}\n")

    print("Checking Ollama setup...")

    use_cloud = bool(args.api_key) or bool(OllamaConfig(api_key="").api_key or "")
    ollama_config = check_and_setup_ollama(
        model=args.model, auto_pull=not args.skip_pull, api_key=args.api_key
    )

    if args.ollama_host:
        ollama_config.host = args.ollama_host

    print("\nStarting research workflow...\n")

    workflow = ResearchWorkflow(
        model_name=args.model,
        base_url=ollama_config.host,
        api_key=ollama_config.api_key,
        offline=args.offline,
    )

    initial_state: ResearchState = {
        "research_topic": args.topic,
        "search_results": [],
        "analyzed_research": "",
        "paper_content": "",
        "markdown_output": "",
        "latex_output": "",
        "iterations": 0,
        "max_iterations": args.max_iterations,
        "supervisor_feedback": "",
        "current_agent": "",
        "approved": False,
    }

    result = workflow.graph.invoke(initial_state)

    print("\n" + "=" * 60)
    print("Research Process Complete!")
    print("=" * 60)

    formatter = OutputFormatter(output_dir=args.output)

    paper_content = result.get("paper_content", "")

    md_path = formatter.save_markdown(paper_content, args.topic)
    print(f"\nMarkdown file saved: {md_path}")

    tex_path = formatter.save_latex(paper_content, args.topic)
    print(f"LaTeX file saved: {tex_path}")

    print("\n" + "=" * 60)
    print("Paper Content Preview:")
    print("=" * 60)
    print(paper_content[:500] + "..." if len(paper_content) > 500 else paper_content)

    print("\n" + "=" * 60)
    print("Supervisor Feedback:")
    print("=" * 60)
    print(result.get("supervisor_feedback", "No feedback available"))

    print(f"\nIterations completed: {result.get('iterations', 0)}")
    print(f"Approved: {result.get('approved', False)}")

    return result


if __name__ == "__main__":
    main()
