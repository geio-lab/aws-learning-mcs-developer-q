#!/bin/bash

echo "🚀 Starting CS Quiz System..."

# Start the MCP server in the background
echo "📡 Starting quiz MCP server on port 8090..."
python3 quiz_mcp_server.py &
SERVER_PID=$!

# Wait a moment for server to start
sleep 3

# Start the Streamlit chatbot
echo "🤖 Starting quiz chatbot interface..."
echo "📱 Open your browser to the URL shown below"
streamlit run quiz_chatbot.py --server.port 8501

# Clean up server when streamlit exits
echo "🛑 Shutting down quiz server..."
kill $SERVER_PID