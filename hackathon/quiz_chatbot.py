import streamlit as st
from strands import Agent
from strands.tools.mcp import MCPClient
from mcp.client.streamable_http import streamablehttp_client

# Configure Streamlit
st.set_page_config(
    page_title="CS Quiz Chatbot",
    page_icon="🧠",
    layout="centered"
)

# Initialize session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

if "agent" not in st.session_state:
    st.session_state.agent = None

@st.cache_resource
def initialize_agent():
    """Initialize the MCP client and agent"""
    try:
        # Connect to the quiz MCP server
        mcp_quiz_server = MCPClient(lambda: streamablehttp_client("http://localhost:8090/mcp"))
        
        # Create the subject expert agent with system prompt
        agent = Agent(
            system_prompt="""You are a Computer Science Quiz Assistant with access to 
            an external quiz service. You can help students with:
            
            1. Listing available quiz topics
            2. Providing quizzes on specific topics
            3. Presenting questions clearly with numbered options
            4. Checking answers and providing feedback
            5. Explaining concepts when needed
            
            Rules:
            - Use the MCP tools to get quiz data
            - Present questions one at a time with clear formatting
            - Give encouraging feedback after each quiz
            - Don't make up quiz content - only use what's available from the service
            
            Be friendly, educational, and supportive in your responses.
            """
        )
        
        # Get available tools from MCP server
        with mcp_quiz_server:
            mcp_tools = mcp_quiz_server.list_tools_sync()
            agent.tool_registry.process_tools(mcp_tools)
        
        return agent, mcp_quiz_server
        
    except Exception as e:
        st.error(f"Failed to connect to quiz server: {e}")
        st.info("Make sure the quiz server is running: `python quiz_mcp_server.py`")
        return None, None

# App header
st.title("🧠 CS Quiz Chatbot")
st.caption("Your interactive Computer Science learning companion")

# Initialize agent if not already done
if st.session_state.agent is None:
    with st.spinner("Connecting to quiz service..."):
        agent, mcp_client = initialize_agent()
        if agent:
            st.session_state.agent = agent
            st.session_state.mcp_client = mcp_client
            st.success("Connected to quiz service!")
        else:
            st.stop()

# Display chat history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Chat input
if prompt := st.chat_input("Ask about quizzes or request a topic..."):
    # Add user message to history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Generate and display assistant response
    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            try:
                with st.session_state.mcp_client:
                    response = st.session_state.agent(prompt)
                    content = str(response)
                
                st.markdown(content)
                st.session_state.messages.append({"role": "assistant", "content": content})
                
            except Exception as e:
                error_msg = f"Sorry, I encountered an error: {str(e)}"
                st.error(error_msg)
                st.session_state.messages.append({"role": "assistant", "content": error_msg})

# Sidebar
with st.sidebar:
    st.header("🎯 Quick Actions")
    
    if st.button("📋 Show Available Topics"):
        st.session_state.messages.append({"role": "user", "content": "What quiz topics are available?"})
        st.rerun()
    
    if st.button("🐍 Python Quiz"):
        st.session_state.messages.append({"role": "user", "content": "Give me a Python basics quiz"})
        st.rerun()
    
    if st.button("📊 Data Structures Quiz"):
        st.session_state.messages.append({"role": "user", "content": "Give me a data structures quiz"})
        st.rerun()
    
    st.markdown("---")
    
    if st.button("🗑️ Clear Chat"):
        st.session_state.messages = []
        st.rerun()
    
    st.markdown("---")
    st.markdown("**💡 Try asking:**")
    st.markdown("• 'What topics are available?'")
    st.markdown("• 'Give me a Python quiz'")
    st.markdown("• 'Test me on data structures'")
    
    # Connection status
    st.markdown("---")
    if st.session_state.agent:
        st.success("🟢 Connected to Quiz Service")
    else:
        st.error("🔴 Not Connected")