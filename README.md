# Research Assistant - Multi-Agent Research Paper Writer

A multi-agent research assistant using LangChain and LangGraph that automates the research paper writing process with Ollama for local LLM inference.

## Architecture

The system uses four specialized AI agents:

1. **Research Agent**: Searches the internet and free databases (DuckDuckGo, Wikipedia, arXiv) without requiring API keys
2. **Analysis Agent**: Sorts and organizes the research findings
3. **Writer Agent**: Writes the paper based on the markdown template
4. **Supervisor Agent**: Oversees all agents and provides corrections when necessary

## Workflow

```
Research Topic → Research Agent → Analysis Agent → Writer Agent → Supervisor Agent
                                                       ↑                    │
                                                       └────────────────────┘
                                                         (revision loop)
```

## Installation

```bash
pip install -r requirements.txt
```

### Prerequisites

- Python 3.9+
- [Ollama](https://ollama.ai) installed and running locally

### Setup Ollama

```bash
# Install Ollama from https://ollama.ai
# Then pull the default model:
ollama pull glm-5:cloud

# Or use other available models:
ollama pull llama3.2
ollama pull phi3.5
ollama pull glm-4.6:cloud
```

### Ollama Cloud (with API Key)

To use Ollama Cloud with glm5:

```bash
# Set your API key in .env or via command line
export OLLAMA_API_KEY=your-api-key

# Or pass it directly
python main.py --topic "Your Topic" --api-key your-api-key
```

## Usage

### Check Ollama Status

```bash
python main.py --status
```

### Basic Usage

```bash
python main.py --topic "Artificial Intelligence in Healthcare"
```

### Advanced Options

```bash
python main.py \
    --topic "Quantum Computing Applications" \
    --model llama3.2 \
    --ollama-host http://localhost:11434 \
    --output my_output \
    --max-iterations 5
```

### Command Line Arguments

| Argument | Short | Description | Default |
|----------|-------|-------------|---------|
| `--topic` | `-t` | Research topic (required) | - |
| `--model` | `-m` | LLM model to use | glm-5:cloud |
| `--ollama-host` | `-H` | Ollama host URL | http://localhost:11434 |
| `--api-key` | `-k` | Ollama Cloud API key | - |
| `--output` | `-o` | Output directory | output |
| `--max-iterations` | `-i` | Max revision iterations | 3 |
| `--skip-pull` | - | Skip automatic model pulling | false |
| `--status` | - | Print Ollama status and exit | false |

## Configuration

### Environment Variables

Create a `.env` file (copy from `.env.example`):

```env
# Ollama Configuration
OLLAMA_MODEL=glm-5:cloud
OLLAMA_HOST=http://localhost:11434

# For Ollama Cloud with API key
# OLLAMA_API_KEY=your-api-key
```

### Remote Ollama Instance

To use a remote Ollama server or Ollama Cloud:

```bash
# Ollama Cloud with API key
python main.py --topic "Your Topic" --api-key your-api-key

# Or set in .env
OLLAMA_API_KEY=your-api-key
```

Or set in `.env`:
```env
OLLAMA_API_KEY=your-api-key
OLLAMA_CLOUD_HOST=https://api.ollama.cloud
```

## Output Files

The system generates two files in the output directory:

1. **Markdown file** (`.md`): Human-readable research paper
2. **LaTeX file** (`.tex`): Scientific paper format for publication

## Project Structure

```
research_assistant/
├── main.py                     # Entry point
├── requirements.txt            # Dependencies
├── .env.example               # Environment config template
├── src/
│   ├── __init__.py
│   ├── state.py               # State definitions
│   ├── workflow.py            # LangGraph workflow
│   ├── ollama_config.py       # Ollama configuration & setup
│   ├── output_formatter.py    # MD/LaTeX formatter
│   ├── agents/
│   │   ├── __init__.py
│   │   ├── research_agent.py      # Search agent
│   │   ├── analysis_agent.py      # Sort/organize agent
│   │   ├── writer_agent.py        # Paper writer agent
│   │   └── supervisor_agent.py     # Quality control agent
│   └── tools/
│       ├── __init__.py
│       └── search_tools.py        # Free search tools
├── templates/
│   ├── paper_template.md      # Markdown template
│   └── paper_template.tex     # LaTeX template
└── output/                    # Generated papers
```

## Features

- **Local & Cloud LLM**: Supports local Ollama and Ollama Cloud with API key
- **Default Model**: glm5 via Ollama Cloud (configurable)
- **Free Tools**: Uses DuckDuckGo, Wikipedia, and arXiv (no API keys required)
- **Iterative Refinement**: Supervisor can request revisions up to max iterations
- **Dual Output**: Generates both Markdown and LaTeX formats
- **Configurable**: Adjustable model, iterations, output directory, and Ollama host

## Supported Models

Works with any Ollama-compatible model. Available on your system:

| Model | Size | Status |
|-------|------|--------|
| glm-5:cloud | cloud | Default (cloud model) |
| glm-4.6:cloud | cloud | Alternative cloud model |
| llama3.2:latest | 2.0 GB | Local model |
| phi3.5:latest | 2.2 GB | Local model |
| llama3.1:8b | 4.9 GB | Larger local model |

Use any of these with `--model <model_name>`

## Example Workflow

```python
from src.workflow import ResearchWorkflow
from src.ollama_config import check_and_setup_ollama

# Setup Ollama (local or cloud)
config = check_and_setup_ollama(model="glm-5:cloud", api_key="your-api-key")

# Create workflow
workflow = ResearchWorkflow(
    model_name="glm-5:cloud",
    base_url=config.host,
    api_key=config.api_key
)

# Run research
result = workflow.run("Machine Learning in Drug Discovery")

print(result["paper_content"])
```

## Troubleshooting

### Ollama Not Running

```
Error: Ollama is not running!
```

**Solution**: Start Ollama:
```bash
ollama serve
```

### Model Not Found

```
Model 'glm-5:cloud' not found locally.
```

**Solution**: Pull the model:
```bash
ollama pull glm-5:cloud
```

Or use an already installed model like `llama3.2`:
```bash
python main.py --topic "Topic" --model llama3.2
```

### Connection Issues

If using a remote Ollama instance, ensure:
1. Ollama is running on the remote server
2. Firewall allows connections on port 11434
3. Use `--ollama-host` flag or set `OLLAMA_HOST` in `.env`

## License

MIT License