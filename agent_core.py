# agent_core.py
import os
from dotenv import load_dotenv
from langchain.agents import initialize_agent, Tool
from langchain_community.chat_models import ChatOllama
from langchain.memory import ConversationBufferMemory
from langchain_community.tools.tavily_search import TavilySearchResults
from langgraph.graph import StateGraph, START, END

load_dotenv()

# --- 1. Define LLM ---
llm = ChatOllama(model="llama3")

# --- 2. Define Tools ---

# CHANGE 1: Instantiate the Tavily tool first
tavily_tool = TavilySearchResults(max_results=3)

# Original calculator function (no changes here)
def calculator(expression):
    try:
        return str(eval(expression))
    except Exception as e:
        return f"Error: {e}"

# CHANGE 2: Wrap the Tavily tool in a Tool object.
# This gives it a simple name ("WebSearch") and a clear description for the agent.
tools = [
    Tool(
        name="WebSearch",
        func=tavily_tool.run, # Use the .run method of the instantiated tool
        description="Useful for searching the web for current events, facts, and up-to-date information."
    ),
    Tool(
        name="Calculator",
        func=calculator,
        description="Useful for solving math problems and calculations."
    )
]

# --- 3. Memory ---
# (No changes needed here)
memory = ConversationBufferMemory(memory_key="chat_history")

# --- 4. Initialize Agent ---
# (No changes needed here)
agent = initialize_agent(
    tools,
    llm,
    agent_type="chat-conversational-react-description",
    memory=memory,
    verbose=True
)

# --- 5. LangGraph State Machine ---
# (No changes needed here)
class ConversationState:
    def __init__(self):
        self.memory = memory

def build_graph():
    graph = StateGraph(ConversationState)
    graph.add_node("conversation", lambda s: print("Conversation started"))
    graph.add_edge(START, "conversation")
    graph.add_edge("conversation", END)
    return graph.compile()

conversation_graph = build_graph()

# --- 6. Function to run the agent ---
# (No changes needed here)
def get_agent_response(user_input):
    return agent.run(user_input)