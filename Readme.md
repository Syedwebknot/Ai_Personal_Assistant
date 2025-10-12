

🤖 AI Personal Assistant
A sophisticated, multi-tool AI agent built with LangChain that can answer questions about uploaded documents (RAG), search the web for real-time information, and maintain conversational memory. This project is built with a modern Python stack, runs a local LLM via Ollama, and features a clean, interactive user interface.
This project was developed as the final deliverable for the AI Developer Bootcamp, covering concepts from agentic foundations to advanced RAG pipelines and API integration.
🚀 Features
●	📚 RAG on Your Documents: Upload a PDF and get precise answers based on its content.
●	🌐 Real-Time Web Search: Integrated with Tavily Search to access up-to-date information from the internet for questions beyond the document's scope.
●	🧠 Conversational Memory: Remembers the context of your chat, allowing for natural follow-up questions.
●	🔒 Private & Local: Runs entirely on your local machine using Ollama (with Llama 3 or Phi-3 models), ensuring your data remains private.
●	🔄 Context Control: A "Clear Context" button allows you to completely reset the document and conversation memory for a fresh start at any time.
🛠️ Tech Stack & Architecture
This project uses a modern, decoupled architecture to separate the user interface from the core AI logic.
●	Frontend: Streamlit
●	Backend API: FastAPI
●	Core AI Framework: LangChain & LangGraph principles
●	Local LLM: Ollama (running Llama 3, Phi-3, or other models)
●	Vector Database: ChromaDB
●	Web Search: Tavily Search API
●	Observability: LangSmith




System Architecture
The frontend and backend run as separate processes and communicate via HTTP requests.
![System Architecture](assests/sa.png)

📂 Project Structure
The project is organized into a clean, modular structure:
AI_PERSONAL_ASSANT/
├── backend/                # Contains all backend FastAPI logic
│   ├── main.py             # FastAPI server, agent definition, and API endpoints
│   └── rag.py              # RAG pipeline logic (loading, chunking, storing)
├── vector_db/              # Stores the persistent ChromaDB vector data
├── .env                    # Environment variables (API keys)
├── app.py                  # The Streamlit frontend application
├── README.md               # This documentation file
└── requirements.txt        # Project dependencies

⚙️ Setup and Installation
Follow these steps to set up and run the project on your local machine.
1. Prerequisites
●	Python 3.9+
●	Ollama installed and running.
2. Pull the LLM Model
After installing Ollama, pull a model. We recommend phi3 for better performance.
ollama pull llama3

(You can also use phi3, which is faster).
3. Clone & Set Up the Project
# Clone the repository
git clone <your-repository-url>
cd AI_PERSONAL_ASSISTANT

# Create and activate a virtual environment
python -m venv venv

# Windows
.\venv\Scripts\activate

# macOS/Linux
source venv/bin/activate

# Install all dependencies
pip install -r requirements.txt

4. Configure Environment Variables
1.	Create a file named .env in the root of the project.
2.	Sign up for a free API key at Tavily.com.
3.	Sign up for LangSmith to enable tracing.
4.	Add your keys to the .env file:
TAVILY_API_KEY="your_tavily_api_key"

For LangSmith Tracing:
LANGCHAIN_TRACING_V2="true"
LANGCHAIN_PROJECT="ai-personal-assistant"
LANGCHAIN_API_KEY="your_langsmith_api_key"

▶️ How to Run
This application requires two separate terminal instances.
Terminal 1: Start the Backend Server
# Make sure your virtual environment is activated
python backend/main.py

Keep this terminal running.
Terminal 2: Start the Frontend Application
# Open a new terminal and activate the virtual environment
streamlit run app.py

The application will open in your web browser.
📖 How to Use
●	Upload a Document: Use the sidebar to upload a PDF. The system will automatically clear any previous document and process the new one.
●	Ask Questions: Use the chat input to ask questions. The agent will decide whether to answer from the document or search the web.
●	Start a New Conversation: If you want to completely reset the agent's memory (both document and conversation), click the "Clear Context & Start New Chat" button in the sidebar.
💡 Development Journey & Key Learnings
This project involved several key challenges and learning opportunities:
●	Initial Quota Issues: The project was initially blocked by OpenAI API quota limits, which prompted a successful migration to a local LLM setup using Ollama. This provided a cost-effective and private solution for development.
●	Agent Tool Confusion: Early agent versions would get stuck in loops or fail to select the correct tool. This was resolved by implementing more robust tool definitions and upgrading to LangChain's modern create_react_agent, which leverages a more reliable ReAct framework.
●	Persistent File Locking (WinError 32): The most significant technical challenge was a persistent file-locking issue on Windows, where the running agent would prevent the vector database files from being deleted. After several attempts (including garbage collection and retries), this was definitively solved by re-architecting the backend to use the official chromadb client's .reset() method and managing the agent's lifecycle with FastAPI's lifespan manager. This was a critical lesson in robust resource management.


Below is a screenshot of the final, working application successfully answering a question based on an uploaded document.
 
![Final Application Screenshot](assests/savee4.png)
![Final Application Screenshot](assests/working_model.png)


