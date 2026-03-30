"""
Research Assistant Package
"""

from .state import ResearchState
from .workflow import ResearchWorkflow
from .output_formatter import OutputFormatter
from .ollama_config import OllamaConfig, check_and_setup_ollama

__all__ = [
    "ResearchState",
    "ResearchWorkflow",
    "OutputFormatter",
    "OllamaConfig",
    "check_and_setup_ollama",
]
__version__ = "1.0.0"
