# CS Quiz Chatbot System

A ChatGPT-style quiz chatbot built with Strands Agents and MCP (Model Context Protocol).

## Components

- **quiz_mcp_server.py** - MCP server providing quiz data and tools (port 8090)
- **quiz_chatbot.py** - Streamlit chatbot interface with chat memory
- **subject_expert_with_mcp.py** - Command-line version of the expert

## Quick Start

### Option 1: Use the startup script
```bash
./start_quiz_system.sh
```

### Option 2: Manual startup
```bash
# Terminal 1 - Start the MCP server
python3 quiz_mcp_server.py

# Terminal 2 - Start the chatbot
streamlit run quiz_chatbot.py
```

## Features

- 🤖 ChatGPT-style interface with persistent chat memory
- 📋 Available quiz topics: Python Basics, Data Structures
- 🎯 Quick action buttons for common requests
- 💬 Natural language interaction
- 🔄 Real-time connection to quiz service

## Usage Examples

- "What quiz topics are available?"
- "Give me a Python basics quiz"
- "Test me on data structures"
- "Show me all available topics"

## Architecture

```
User ↔ Streamlit UI ↔ Strands Agent ↔ MCP Client ↔ MCP Server (Quiz Data)
```

The system uses MCP to provide a clean separation between the AI agent and the quiz data service.