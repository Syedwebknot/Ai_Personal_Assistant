import os
import uvicorn
import shutil
import gc
from contextlib import asynccontextmanager
from fastapi import FastAPI, UploadFile, File, Form, Request
from fastapi.responses import JSONResponse
from tempfile import NamedTemporaryFile
from dotenv import load_dotenv

load_dotenv()

# --- Component Imports ---
from rag import load_and_store_document, create_rag_tool, client as chroma_client
from langchain.agents import create_react_agent, AgentExecutor, Tool
from langchain.memory import ConversationBufferMemory
from langchain_ollama import ChatOllama
from langchain_tavily import TavilySearch
from langchain import hub

# --- Agent & App Setup ---

def calculator(expression: str) -> str:
    """A simple calculator that evaluates a string expression."""
    try:
        # A safeguard against malicious code injection
        if not all(c in "0123456789+-*/(). " for c in expression):
            return "Error: Invalid characters in expression."
        return str(eval(expression))
    except Exception as e:
        return f"Error: {e}"

def setup_agent():
    """Creates and returns a new agent executor instance with a custom prompt."""
    print("Setting up new agent executor...")
    
    memory = ConversationBufferMemory(memory_key="chat_history", return_messages=True)
    
    # The model has been set back to llama3 as requested.
    llm = ChatOllama(model="llama3", temperature=0)
    
    # Explicitly wrap the Tavily tool for clarity and control
    tavily_tool = Tool(
        name="WebSearch",
        func=TavilySearch().run,
        description="A powerful web search engine. Use this for any questions about current events, real-time information (like weather or store hours), or specific people, places, or products. The input should be a search query."
    )
    
    rag_tool = create_rag_tool()
    
    calculator_tool = Tool(
        name="Calculator",
        func=calculator,
        description="Use this tool for any mathematical calculations, arithmetic, or questions involving numbers. Input should be a valid mathematical expression.",
    )
    
    tools = [tavily_tool, rag_tool, calculator_tool]

    # Stricter instructions referencing the new, simpler tool name
    instructions = """
    You are a precise and factual AI personal assistant. You must operate as a reasoning engine that strictly uses tools to answer user questions. Do not rely on your internal knowledge for factual queries.

    **Your Strict Rules:**
    1.  For any math, calculation, or numerical question, you **MUST** use the 'Calculator' tool.
    2.  For any question about current events, real-time information (e.g., weather, store hours), or specific people, places, or products, you **MUST** use the 'WebSearch' tool.
    3.  For any question about the user's uploaded document, you **MUST** use the 'DocumentQueryTool'.
    4.  If the user is just making small talk (e.g., "hello"), you can answer directly. Otherwise, you must use a tool.
    """
    
    base_prompt = hub.pull("hwchase17/react-chat")
    prompt = base_prompt.partial(instructions=instructions)
    
    agent = create_react_agent(llm, tools, prompt)
    agent_executor = AgentExecutor(
        agent=agent, tools=tools, memory=memory, verbose=True, handle_parsing_errors=True
    )
    print("Agent executor setup complete.")
    return agent_executor

# --- The rest of the file (lifespan manager and endpoints) remains the same ---
@asynccontextmanager
async def lifespan(app: FastAPI):
    print("Server starting up...")
    app.state.agent_executor = setup_agent()
    yield
    print("Server shutting down...")

app = FastAPI(title="AI Assistant Backend", version="1.0", lifespan=lifespan)

def clear_and_rebuild_agent(app_instance: FastAPI):
    print("Clearing context and rebuilding agent...")
    app_instance.state.agent_executor = None
    gc.collect()
    try:
        chroma_client.reset()
        print("ChromaDB client reset successfully.")
        app_instance.state.agent_executor = setup_agent()
        return True
    except Exception as e:
        print(f"An error occurred while clearing and rebuilding agent: {e}")
        try:
            app_instance.state.agent_executor = setup_agent()
        except Exception as agent_e:
            print(f"Failed to set up new agent after reset error: {agent_e}")
        return False

@app.post("/clear_context")
async def clear_context_endpoint(request: Request):
    if clear_and_rebuild_agent(request.app):
        return JSONResponse(content={"status": "success", "message": "Document context and memory cleared."}, status_code=200)
    else:
        return JSONResponse(content={"status": "error", "message": "Failed to clear old context."}, status_code=500)

@app.post("/upload")
async def upload_document(request: Request, file: UploadFile = File(...)):
    if not clear_and_rebuild_agent(request.app):
        return JSONResponse(content={"status": "error", "message": "Failed to clear old context before upload."}, status_code=500)
    try:
        with NamedTemporaryFile(delete=False, suffix=".pdf") as tmp:
            tmp.write(await file.read())
            tmp_path = tmp.name
        result = load_and_store_document(tmp_path)
        os.unlink(tmp_path)
        return JSONResponse(content={"status": "success", "message": result}, status_code=200)
    except Exception as e:
        return JSONResponse(content={"status": "error", "message": str(e)}, status_code=500)

@app.post("/chat")
async def chat_with_agent(request: Request, prompt: str = Form(...)):
    agent_executor = request.app.state.agent_executor
    if agent_executor is None:
        return JSONResponse(content={"status": "error", "message": "Agent not initialized."}, status_code=500)
    try:
        response = agent_executor.invoke({"input": prompt})
        return JSONResponse(content={"response": response['output']}, status_code=200)
    except Exception as e:
        return JSONResponse(content={"status": "error", "message": str(e)}, status_code=500)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)

