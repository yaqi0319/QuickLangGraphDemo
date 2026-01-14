# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a LangGraph framework validation system that implements the "LLM → Skills (Nodes) → MCP (Model Context Protocol) → Network Message" minimal closed loop. The system can understand user instructions, call corresponding tools, and send JSON messages via TCP protocol.

## Architecture

The system follows an enhanced four-layer architecture with intelligent error handling:

1. **LLM Layer** (`model_config.py`) - Configures the large language model and binds tools
2. **MCP Tools Layer** (`tcp_tool.py`) - Implements TCP communication with intelligent response analysis
3. **LangGraph Workflow Layer** (`langgraph_workflow.py`) - Manages state machine with error detection and flow control
4. **Validation Layer** (`demo_validation.py`) - Provides testing and interactive demonstration

### Key Components

- **State Machine**: Defined in `langgraph_workflow.py` with `State` class containing error tracking
- **Tool Functions**: 8 scanner control tools in `tcp_tool.py` with precise response validation
- **Model Binding**: LLM with tool binding in `model_config.py` using OpenAI-compatible API
- **TCP Communication**: Connects to `127.0.0.1:3001` with response validation and timeout handling
- **Error Handling**: Intelligent error detection and workflow termination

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
- Connection timeout: 10 seconds (send + receive)
- Response timeout: 10 seconds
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

### Enhanced Features

- **Intelligent Response Validation**: TCP tools now validate server responses using precise criteria:
  - Command must return corresponding `*Finished` command with `result: "success"`
  - Status commands require valid response content
  - Automatic error detection and workflow termination

- **Smart Tool Calling**: LLM intelligently decides tool invocation based on:
  - Precise tool descriptions with dependency constraints
  - Current system state awareness
  - Error recovery and graceful degradation

- **Error Handling**: Enhanced error detection and handling:
  - TCP connection failures are properly handled
  - Invalid responses trigger workflow termination
  - Clear error messages with recovery suggestions

### Architecture Patterns

- **Single LLM Architecture**: Simplified design with one LLM handling both intent analysis and response interpretation
- **Stateful Workflow**: LangGraph state machine tracks errors and prevents invalid operations
- **Responsive Communication**: TCP tools receive and validate server responses before proceeding

### Response Validation Criteria

For a command to be considered successful, the server response must meet:
- `cmd` field must equal `{sent_command}Finished`
- `result` field must equal `"success"`
- Status commands require valid command response

All scanner commands are sent as JSON objects (e.g., `{"cmd": "init"}`) and responses are validated accordingly.

## Common Development Tasks

### Adding New Tools
1. Add tool function to `tcp_tool.py` with precise description and dependency constraints
2. Update `SCANNER_TOOLS` list
3. Add mapping to `TOOL_FUNCTIONS` in `model_config.py`
4. Define response validation criteria for the new command
5. Update documentation

### Modifying Workflow
- Edit node logic in `langgraph_workflow.py`
- Update state definition if needed
- Modify conditional edges for flow control
- Ensure error handling logic is maintained

### Testing Changes
- Use `demo_validation.py` for interactive testing
- Monitor TCP communication with tools like NetAssist.exe
- Check LLM tool calling behavior and response validation
- Test error scenarios to ensure proper workflow termination

### Response Validation Updates
When modifying response validation logic:
- Update the precise criteria in `tcp_tool.py` `send_scanner_command` function
- Ensure new validation rules match server response patterns
- Test with both success and failure scenarios