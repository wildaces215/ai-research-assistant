# Research Assistant - Multi-Agent AI Research Paper Writer

[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

A multi-agent research assistant that automates the academic research paper writing process using LangChain, LangGraph, and Ollama. The system searches multiple sources, analyzes findings, and produces properly formatted academic papers with citations.

## Overview

This project orchestrates four specialized AI agents that work together to produce high-quality research papers:

1. **Research Agent** - Searches DuckDuckGo, Wikipedia, arXiv, and PubMed for relevant information
2. **Analysis Agent** - Organizes, filters, and synthesizes research findings
3. **Writer Agent** - Produces a structured academic paper following best practices
4. **Supervisor Agent** - Reviews output and requests revisions until quality standards are met

The agents iterate through revision cycles until the paper meets academic standards for completeness, citations, structure, and content quality.

## Features

- **Multi-Source Research**: Searches 4 sources (DuckDuckGo, Wikipedia, arXiv, PubMed)
- **Offline Mode**: Can run without internet using only LLM knowledge
- **Proper Citations**: Generates APA 7th Edition formatted citations
- **Iterative Refinement**: Supervisor ensures quality through revision loops
- **Dual Output**: Both Markdown and LaTeX formats
- **Flexible Model Support**: Works with Ollama Cloud or local Ollama models
- **No API Keys Required**: Uses free open-access search sources

## Architecture

```
┌─────────────────┐
│   User Topic    │
└────────┬────────┘
         ▼
┌─────────────────┐     ┌─────────────────┐
│ Research Agent  │────▶│  Analysis Agent │
│  - DuckDuckGo   │     │  - Organize     │
│  - Wikipedia    │     │  - Synthesize   │
│  - arXiv        │     │  - Filter       │
│  - PubMed       │     └────────┬────────┘
└─────────────────┘              │
                                 ▼
                        ┌─────────────────┐
                        │  Writer Agent   │
                        │  - Structure    │
                        │  - Citations    │
                        │  - Content      │
                        └────────┬────────┘
                                 │
                                 ▼
                        ┌─────────────────┐
                        │Supervisor Agent │
                        │  - Quality Check│
                        │  - Approve/     │
                        │    Revise       │
                        └────────┬────────┘
                                 │
                    ┌────────────┴────────────┐
                    │                           │
                    ▼                           ▼
            ┌─────────────┐             ┌──────────────┐
            │  Revise     │             │   APPROVED   │
            │  (Loop back)│             │   ✓ Output   │
            └─────────────┘             └──────────────┘
```

## Installation

### Prerequisites

- Python 3.9 or higher
- [Ollama](https://ollama.ai) (for local models) or Ollama Cloud account

### Quick Start

```bash
# Clone the repository
git clone https://github.com/yourusername/research-assistant.git
cd research-assistant

# Install dependencies
pip install -r requirements.txt

# Set up environment (optional)
cp .env.example .env
# Edit .env with your settings

# Run with default settings
python main.py --topic "Your Research Topic Here"
```

## Usage

### Basic Usage

```bash
# Using offline mode (LLM only, no web searches)
python main.py --topic "What is the optimal diet for a 30 year old" --offline

# Using online mode (searches DuckDuckGo, Wikipedia, arXiv, PubMed)
python main.py --topic "Machine Learning in Drug Discovery"

# With custom settings
python main.py \
    --topic "Quantum Computing Applications" \
    --model llama3.2 \
    --max-iterations 2 \
    --output ./my_papers
```

### Command Line Arguments

| Argument | Short | Description | Default |
|----------|-------|-------------|---------|
| `--topic` | `-t` | Research topic (required) | - |
| `--model` | `-m` | LLM model to use | glm-5:cloud |
| `--offline` | - | Run without web searches | false |
| `--max-iterations` | `-i` | Max revision loops | 3 |
| `--output` | `-o` | Output directory | output |
| `--api-key` | `-k` | Ollama Cloud API key | - |
| `--status` | - | Print configuration status | false |

### Environment Variables

Create a `.env` file (see `.env.example`):

```env
# Model Configuration
OLLAMA_MODEL=glm-5:cloud

# For Ollama Cloud (optional)
OLLAMA_API_KEY=your-api-key

# For local Ollama (optional)
OLLAMA_HOST=http://localhost:11434
```

## Supported Models

Works with any Ollama-compatible model:

| Model | Type | Best For |
|-------|------|----------|
| glm-5:cloud | Cloud | High quality, fast (default) |
| llama3.2 | Local | Balanced performance |
| phi3.5 | Local | Efficient, capable |
| llama3.1:8b | Local | Higher quality output |

```bash
# Use a specific model
python main.py --topic "Your topic" --model llama3.2
```

## Output

The system produces two files:

### 1. Markdown (`.md`)
Human-readable format with proper sections, citations, and formatting.

### 2. LaTeX (`.tex`)
Publication-ready format for academic journals and conferences.

Both files are saved to the output directory (default: `output/`) with timestamps.

## Project Structure

```
research_assistant/
├── main.py                      # Entry point
├── requirements.txt             # Python dependencies
├── .env.example                 # Environment template
├── .gitignore                   # Git ignore rules
├── README.md                    # This file
├── src/
│   ├── __init__.py
│   ├── state.py                 # LangGraph state definitions
│   ├── workflow.py               # Agent orchestration
│   ├── ollama_config.py          # Ollama configuration
│   ├── output_formatter.py       # Output formatting
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── research_agent.py     # Search and gather
│   │   ├── analysis_agent.py     # Organize findings
│   │   ├── writer_agent.py       # Generate paper
│   │   └── supervisor_agent.py   # Quality control
│   └── tools/
│       ├── __init__.py
│       └── search_tools.py        # Search tool implementations
└── templates/
    ├── paper_template.md          # Paper structure template
    └── paper_template.tex         # LaTeX template
```

## API Reference

### Programmatic Usage

```python
from src.workflow import ResearchWorkflow
from src.output_formatter import OutputFormatter

# Create workflow
workflow = ResearchWorkflow(
    model_name="glm-5:cloud",
    offline=True  # Set to False to enable web searches
)

# Run research
result = workflow.run("Your research topic")

# Get output
paper_content = result["paper_content"]
print(paper_content)

# Save to custom location
formatter = OutputFormatter(output_dir="./papers")
md_path = formatter.save_markdown(paper_content, "my_topic")
print(f"Saved to: {md_path}")
```

### Customizing Agents

Each agent can be configured independently:

```python
from src.agents.research_agent import ResearchAgent
from src.agents.writer_agent import WriterAgent

# Custom research agent
research_agent = ResearchAgent(
    model_name="llama3.2",
    offline=False
)

# Custom writer agent  
writer_agent = WriterAgent(
    model_name="glm-5:cloud"
)
```

## Paper Quality Standards

The Supervisor Agent enforces these quality criteria:

1. **Complete Sections**: All required sections present (Abstract, Introduction, Literature Review, Methodology, Results, Discussion, Conclusion, References)
2. **Proper Citations**: All claims supported by in-text citations in APA format
3. **Thorough Limitations**: Honest assessment of study limitations
4. **Quantitative Data**: Specific numbers and statistics where applicable
5. **Research Design**: Type clearly specified (systematic review, meta-analysis, etc.)
6. **Evidence-Based**: All claims backed by cited sources

## Troubleshooting

### Common Issues

**Import Errors**

```bash
# Ensure all dependencies are installed
pip install -r requirements.txt

# If using PubMed, ensure biopython is installed
pip install biopython
```

**Connection Errors**

```bash
# Check Ollama status
python main.py --status

# For VPN/proxy issues, use offline mode
python main.py --topic "Your topic" --offline
```

**Model Not Found**

```bash
# List installed models
ollama list

# Pull a model
ollama pull glm-5:cloud
ollama pull llama3.2
```

## Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

### Development Setup

```bash
# Clone your fork
git clone https://github.com/yourusername/research-assistant.git
cd research-assistant

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run tests (when available)
python -m pytest
```

## Security Notes

- **API Keys**: Never commit `.env` files or API keys to version control
- **Output Files**: Generated papers are excluded from git by default
- **Sensitive Topics**: Review generated content before sharing publicly

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Acknowledgments

- [LangChain](https://github.com/langchain-ai/langchain) - Agent framework
- [LangGraph](https://github.com/langchain-ai/langgraph) - Workflow orchestration
- [Ollama](https://ollama.ai) - LLM inference
- [NCBI E-utilities](https://www.ncbi.nlm.nih.gov/books/NBK25501/) - PubMed search API

## Citation

If you use this tool in your research, please cite:

```bibtex
@software{research_assistant,
  author = {Your Name},
  title = {Research Assistant: Multi-Agent AI Research Paper Writer},
  year = {2024},
  url = {https://github.com/yourusername/research-assistant}
}
```

## Support

- **Issues**: [GitHub Issues](https://github.com/yourusername/research-assistant/issues)
- **Discussions**: [GitHub Discussions](https://github.com/yourusername/research-assistant/discussions)

---

**Happy researching!** 📚🔬