# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a LangGraph framework validation system that implements the "LLM → Skills (Nodes) → MCP (Model Context Protocol) → Network Message" minimal closed loop. The system can understand user instructions, call corresponding tools, and send JSON messages via TCP protocol.

## Architecture

The system follows a four-layer architecture:

1. **LLM Layer** (`model_config.py`) - Configures the large language model and binds tools
2. **MCP Tools Layer** (`tcp_tool.py`) - Implements TCP communication and scanner control commands
3. **LangGraph Workflow Layer** (`langgraph_workflow.py`) - Manages state machine and flow control
4. **Validation Layer** (`demo_validation.py`) - Provides testing and interactive demonstration

### Key Components

- **State Machine**: Defined in `langgraph_workflow.py` with `State` class and agent/tools nodes
- **Tool Functions**: 7 scanner control tools in `tcp_tool.py` that send JSON commands via TCP
- **Model Binding**: LLM with tool binding in `model_config.py` using OpenAI-compatible API
- **TCP Communication**: Connects to `127.0.0.1:3001` to communicate with SDKdemo

## Development Commands

### Environment Setup
```bash
# Install dependencies using uv (recommended)
uv sync

# Activate virtual environment (Windows PowerShell)
.venv\Scripts\Activate.ps1

# Or use uv run without activation
uv run python demo_validation.py
```

### Running the System
```bash
# Basic validation test
uv run python demo_validation.py

# Interactive demo mode
uv run python demo_validation.py  # Follow prompts for interactive mode
```

### Development Tools
```bash
# Install development dependencies
uv sync --with dev

# Run tests (if available)
uv run pytest

# Format code
uv run black .
uv run isort .
```

## Configuration

### Model Configuration
Edit `model_config.py` to set:
- `openai_api_key`: Your API key
- `openai_api_base`: API endpoint URL
- `model_name`: Model identifier

### TCP Configuration
- Default connection: `127.0.0.1:3001`
- Timeout: 5 seconds
- Ensure SDKdemo is running and listening on port 3001

## Key Files and Their Roles

- `tcp_tool.py`: Contains all TCP communication functions and tool definitions
- `model_config.py`: Central configuration for LLM and tool binding
- `langgraph_workflow.py`: Implements the LangGraph state machine
- `demo_validation.py`: Main entry point for testing and demonstration
- `pyproject.toml`: Project configuration and dependencies
- `README.md`: User documentation and setup instructions
- `DESIGN.md`: System architecture and design documentation

## Important Notes

- The system uses a state machine pattern where messages flow between agent and tools nodes
- Tools are automatically bound to the LLM and invoked based on user intent
- TCP communication is synchronous with timeout handling
- All scanner commands are sent as JSON objects (e.g., `{"cmd": "init"}`)

## Common Development Tasks

### Adding New Tools
1. Add tool function to `tcp_tool.py`
2. Update `SCANNER_TOOLS` list
3. Add mapping to `TOOL_FUNCTIONS` in `model_config.py`
4. Update documentation

### Modifying Workflow
- Edit node logic in `langgraph_workflow.py`
- Update state definition if needed
- Modify conditional edges for flow control

### Testing Changes
- Use `demo_validation.py` for interactive testing
- Monitor TCP communication with tools like NetAssist.exe
- Check LLM tool calling behavior