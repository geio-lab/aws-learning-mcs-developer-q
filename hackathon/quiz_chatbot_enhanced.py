import streamlit as st
from strands import Agent
from strands.tools.mcp import MCPClient
from mcp.client.streamable_http import streamablehttp_client
import time
import random

# Configure Streamlit
st.set_page_config(
    page_title="CS Quiz Chatbot",
    page_icon="🧠",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for stunning UI
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');
    
    .stApp {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        font-family: 'Inter', sans-serif;
    }
    
    .main-header {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(20px);
        border-radius: 20px;
        padding: 2rem;
        margin-bottom: 2rem;
        border: 1px solid rgba(255, 255, 255, 0.2);
        text-align: center;
        animation: fadeInDown 0.8s ease-out;
    }
    
    .main-header h1 {
        color: white;
        font-size: 3rem;
        font-weight: 700;
        margin: 0;
        text-shadow: 0 4px 8px rgba(0,0,0,0.3);
    }
    
    .main-header p {
        color: rgba(255, 255, 255, 0.8);
        font-size: 1.2rem;
        margin: 0.5rem 0 0 0;
    }
    

    
    .sidebar-card {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(20px);
        border-radius: 15px;
        padding: 1.5rem;
        margin: 1rem 0;
        border: 1px solid rgba(255, 255, 255, 0.2);
        transition: all 0.3s ease;
    }
    
    .sidebar-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 25px rgba(0,0,0,0.15);
    }
    
    .status-connected {
        background: linear-gradient(135deg, #a8edea, #fed6e3);
        color: #2d5a27;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 600;
        text-align: center;
        animation: pulse 2s infinite;
    }
    
    .status-disconnected {
        background: linear-gradient(135deg, #ff9a9e, #fecfef);
        color: #8b0000;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 600;
        text-align: center;
    }
    
    .floating-particles {
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        pointer-events: none;
        z-index: -1;
    }
    
    .particle {
        position: absolute;
        background: rgba(255, 255, 255, 0.1);
        border-radius: 50%;
        animation: float 6s ease-in-out infinite;
    }
    
    @keyframes fadeInDown {
        from { opacity: 0; transform: translateY(-30px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.05); }
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        33% { transform: translateY(-20px) rotate(120deg); }
        66% { transform: translateY(10px) rotate(240deg); }
    }
</style>
""", unsafe_allow_html=True)

# Floating particles background
st.markdown("""
<div class="floating-particles">
    <div class="particle" style="left: 10%; top: 20%; width: 4px; height: 4px; animation-delay: 0s;"></div>
    <div class="particle" style="left: 20%; top: 80%; width: 6px; height: 6px; animation-delay: 1s;"></div>
    <div class="particle" style="left: 60%; top: 30%; width: 3px; height: 3px; animation-delay: 2s;"></div>
    <div class="particle" style="left: 80%; top: 70%; width: 5px; height: 5px; animation-delay: 3s;"></div>
    <div class="particle" style="left: 30%; top: 10%; width: 4px; height: 4px; animation-delay: 4s;"></div>
    <div class="particle" style="left: 70%; top: 90%; width: 6px; height: 6px; animation-delay: 5s;"></div>
</div>
""", unsafe_allow_html=True)

# Initialize session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

if "agent" not in st.session_state:
    st.session_state.agent = None

@st.cache_resource
def initialize_agent():
    """Initialize the MCP client and agent"""
    try:
        mcp_quiz_server = MCPClient(lambda: streamablehttp_client("http://localhost:8090/mcp"))
        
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
        
        with mcp_quiz_server:
            mcp_tools = mcp_quiz_server.list_tools_sync()
            agent.tool_registry.process_tools(mcp_tools)
        
        return agent, mcp_quiz_server
        
    except Exception as e:
        st.error(f"Failed to connect to quiz server: {e}")
        st.info("Make sure the quiz server is running: `python quiz_mcp_server.py`")
        return None, None

# Stunning header
st.markdown("""
<div class="main-header">
    <h1>🧠 CS Quiz Chatbot</h1>
    <p>✨ Your AI-powered Computer Science learning companion ✨</p>
</div>
""", unsafe_allow_html=True)

# Initialize agent with loading animation
if st.session_state.agent is None:
    with st.spinner("🔮 Connecting to quiz service..."):
        progress_bar = st.progress(0)
        for i in range(100):
            time.sleep(0.01)
            progress_bar.progress(i + 1)
        
        agent, mcp_client = initialize_agent()
        if agent:
            st.session_state.agent = agent
            st.session_state.mcp_client = mcp_client
            st.balloons()
            st.success("🎉 Connected to quiz service!")
        else:
            st.stop()

# Chat container with custom styling
col1, col2, col3 = st.columns([1, 3, 1])

with col2:
    # Display chat history
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])

    # Enhanced chat input
    if prompt := st.chat_input("💭 Ask about quizzes or request a topic..."):
        # Add user message to history
        st.session_state.messages.append({"role": "user", "content": prompt})
        st.rerun()

# Process new messages
if len(st.session_state.messages) > 0 and st.session_state.messages[-1]["role"] == "user":
    last_message = st.session_state.messages[-1]["content"]
    
    with col2:
        with st.chat_message("assistant"):
            thinking_messages = ["🤔 Thinking...", "🧠 Processing...", "⚡ Analyzing...", "🔍 Searching..."]
            with st.spinner(random.choice(thinking_messages)):
                try:
                    with st.session_state.mcp_client:
                        response = st.session_state.agent(last_message)
                        content = str(response)
                    
                    st.markdown(content)
                    st.session_state.messages.append({"role": "assistant", "content": content})
                    
                except Exception as e:
                    error_msg = f"😅 Oops! I encountered an error: {str(e)}"
                    st.error(error_msg)
                    st.session_state.messages.append({"role": "assistant", "content": error_msg})

# Enhanced Sidebar
with st.sidebar:
    st.markdown("### 🎯 Quick Actions")
    
    if st.button("📋 Show Available Topics", key="topics"):
        st.session_state.messages.append({"role": "user", "content": "What quiz topics are available?"})
        st.rerun()
    
    if st.button("🐍 Python Quiz", key="python"):
        st.session_state.messages.append({"role": "user", "content": "Give me a Python basics quiz"})
        st.rerun()
    
    if st.button("📊 Data Structures Quiz", key="ds"):
        st.session_state.messages.append({"role": "user", "content": "Give me a data structures quiz"})
        st.rerun()
    
    if st.button("🗑️ Clear Chat", key="clear"):
        st.session_state.messages = []
        st.rerun()
    
    st.markdown("---")
    
    if st.session_state.agent:
        st.success("🟢 Connected")
    else:
        st.error("🔴 Disconnected")