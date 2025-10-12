import streamlit as st
import requests

# Define the backend URL
BACKEND_URL = "http://127.0.0.1:8000"

# --- Page Configuration ---
st.set_page_config(page_title="AI Personal Assistant", page_icon="🤖", layout="wide")
st.title("🤖 AI Personal Assistant")

# --- Sidebar ---
with st.sidebar:
    st.header("📄 Document Upload")
    uploaded_file = st.file_uploader("Upload a PDF to ask questions about it", type="pdf")

    if uploaded_file is not None:
        with st.spinner("Processing document..."):
            files = {"file": (uploaded_file.name, uploaded_file.getvalue(), "application/pdf")}
            try:
                response = requests.post(f"{BACKEND_URL}/upload", files=files, timeout=300)
                if response.status_code == 200:
                    st.success("Document uploaded and processed successfully!")
                else:
                    st.error(f"Failed to upload document: {response.text}")
            except requests.exceptions.RequestException as e:
                st.error(f"Connection error: {e}")

    # Add the new "Clear" button feature
    st.header("✨ New Conversation")
    st.markdown("Click below to clear the document context and the conversation history.")
    if st.button("Clear Context & Start New Chat"):
        with st.spinner("Clearing context..."):
            try:
                # Call the new backend endpoint
                response = requests.post(f"{BACKEND_URL}/clear_context")
                if response.status_code == 200:
                    # Clear the chat history in the UI
                    st.session_state.messages = [{"role": "assistant", "content": "Context cleared. How can I help you?"}]
                    st.success("Context cleared successfully!")
                    st.rerun() # Rerun the app to refresh the chat display
                else:
                    st.error("Failed to clear context.")
            except requests.exceptions.RequestException as e:
                st.error(f"Connection error: {e}")


# --- Main Chat Interface ---

# Initialize chat history in session state
if "messages" not in st.session_state:
    st.session_state.messages = [{"role": "assistant", "content": "Hello! How can I help you today?"}]

# Display chat messages from history
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

# Accept user input
if prompt := st.chat_input("Ask me anything..."):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    # Display user message in chat message container
    with st.chat_message("user"):
        st.markdown(prompt)

    # Display assistant response in chat message container
    with st.chat_message("assistant"):
        message_placeholder = st.empty()
        with st.spinner("Thinking..."):
            try:
                # Send prompt to the backend
                response = requests.post(f"{BACKEND_URL}/chat", data={"prompt": prompt})
                if response.status_code == 200:
                    assistant_response = response.json().get("response")
                    message_placeholder.markdown(assistant_response)
                    st.session_state.messages.append({"role": "assistant", "content": assistant_response})
                else:
                    error_message = f"Error: {response.status_code} - {response.text}"
                    message_placeholder.markdown(error_message)
                    st.session_state.messages.append({"role": "assistant", "content": error_message})
            except requests.exceptions.RequestException as e:
                error_message = f"Connection error: {e}"
                message_placeholder.markdown(error_message)
                st.session_state.messages.append({"role": "assistant", "content": error_message})
