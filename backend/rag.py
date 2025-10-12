import os
import chromadb
# FIX 1: Import the Settings class from chromadb.config
from chromadb.config import Settings
from langchain.text_splitter import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader
from langchain_chroma import Chroma
from langchain_huggingface import HuggingFaceEmbeddings
from langchain.tools import Tool

# --- Database Configuration ---
RAG_VECTOR_DB_PATH = "../vector_db"
COLLECTION_NAME = "ai_assistant_collection"

# --- ChromaDB Client ---
# FIX 2: Create a settings object to explicitly allow database resets
# This is the definitive fix for the "Reset is disabled" error.
client_settings = Settings(allow_reset=True)

# Create a persistent client that saves data to disk and can be reset
client = chromadb.PersistentClient(path=RAG_VECTOR_DB_PATH, settings=client_settings)

# --- Embeddings ---
# Initialize the embeddings model once and reuse it
embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

def load_and_store_document(file_path: str) -> str:
    """
    Loads a PDF, splits it, creates embeddings, and stores them in the Chroma collection.
    """
    try:
        # Load the document
        loader = PyPDFLoader(file_path)
        documents = loader.load()

        # Split the document into chunks
        text_splitter = RecursiveCharacterTextSplitter(chunk_size=1000, chunk_overlap=200)
        chunks = text_splitter.split_documents(documents)
        
        # Use the LangChain Chroma wrapper to easily add documents to the collection
        Chroma.from_documents(
            documents=chunks,
            embedding=embeddings,
            client=client,
            collection_name=COLLECTION_NAME,
        )
        
        return "Document processed and stored successfully."
    except Exception as e:
        print(f"An error occurred in RAG pipeline: {e}")
        return "Failed to process the document."

def query_rag(query: str) -> str:
    """
    Queries the Chroma collection for relevant information.
    """
    # Create a LangChain Chroma object to query the existing collection
    vector_store = Chroma(
        client=client,
        collection_name=COLLECTION_NAME,
        embedding_function=embeddings,
    )
    
    # Retrieve relevant documents
    retriever = vector_store.as_retriever(search_kwargs={'k': 3})
    relevant_docs = retriever.invoke(query)
    
    context = "\n".join([doc.page_content for doc in relevant_docs])
    
    if not context.strip():
        return "The document does not contain relevant information for this query."
        
    return f"Based on the document, here is the relevant context:\n{context}"

def create_rag_tool():
    """Creates a LangChain Tool for the RAG functionality."""
    return Tool(
        name="DocumentQueryTool",
        func=query_rag,
        description="Use this tool to answer questions about the user's uploaded documents. It searches the document content for relevant information."
    )

