import streamlit as st
import os
import sys
from pathlib import Path
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import HumanMessage, AIMessage
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationChain

# Add the parent directory to the path to import config
sys.path.append(str(Path(__file__).parent.parent))

from src.app_init import initialize_app, get_app_config

# Streamlit page configuration
st.set_page_config(page_title="My LangChain Chatbot", page_icon="🤖", layout="wide")

# Initialize the application
if not initialize_app():
    st.stop()

# Get configuration
config = get_app_config()

# Get configuration values
openai_api_key = config.get("OPENAI_API_KEY")
langchain_api_key = config.get("LANGCHAIN_API_KEY")
debug_mode = config.get_bool("DEBUG")
environment = config.get("ENVIRONMENT", "development")

# Set LangChain environment variables if available
if langchain_api_key:
    os.environ["LANGCHAIN_API_KEY"] = langchain_api_key

if config.get_bool("LANGCHAIN_TRACING_V2"):
    os.environ["LANGCHAIN_TRACING_V2"] = "true"

langchain_project = config.get("LANGCHAIN_PROJECT")
if langchain_project:
    os.environ["LANGCHAIN_PROJECT"] = langchain_project

# Initialize session state for chat history
if "messages" not in st.session_state:
    st.session_state.messages = []

if "memory" not in st.session_state:
    st.session_state.memory = ConversationBufferMemory(return_messages=True)


# Initialize the OpenAI chat model
@st.cache_resource
def initialize_model():
    """Initialize the OpenAI chat model with caching"""
    return ChatOpenAI(temperature=0.7, api_key=openai_api_key, model="gpt-3.5-turbo")


# Create LangChain prompt template
def create_prompt_template():
    """Create a chat prompt template using LangChain"""
    template = ChatPromptTemplate.from_messages(
        [
            (
                "system",
                """You are a helpful AI assistant. You provide clear, concise, and helpful responses.
        You maintain context from previous messages in the conversation.
        Be friendly, professional, and informative in your responses.""",
            ),
            MessagesPlaceholder(variable_name="history"),
            ("human", "{input}"),
        ]
    )
    return template


# Create conversation chain
@st.cache_resource
def create_conversation_chain():
    """Create a conversation chain using LangChain"""
    llm = initialize_model()
    memory = ConversationBufferMemory(return_messages=True)

    # Create the conversation chain
    conversation = ConversationChain(llm=llm, memory=memory, verbose=True)
    return conversation


def main():
    """Main Streamlit application"""

    # Title and description
    st.title("🤖 Rama Kalagara Chatbot")
    st.markdown("---")
    st.markdown("*Powered by OpenAI GPT and LangChain Framework*")

    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")

        # Environment status section
        st.subheader("🌍 Environment Status")

        # Environment info
        env_status = (
            "🟢 Production" if environment == "production" else "🟡 Development"
        )
        st.markdown(f"**Environment:** {env_status}")

        if debug_mode:
            st.markdown("**Debug Mode:** 🔍 Enabled")

        # API Keys status
        st.subheader("🔑 API Keys")

        if openai_api_key and config.validate_openai_key():
            st.success("✅ OpenAI API Key: Valid")
        elif openai_api_key:
            st.warning("⚠️ OpenAI API Key: Invalid format")
        else:
            st.error("❌ OpenAI API Key: Missing")
            st.info("Set OPENAI_API_KEY environment variable")

        if langchain_api_key:
            st.success("✅ LangChain API Key: Loaded")
            if config.get_bool("LANGCHAIN_TRACING_V2"):
                st.info("📊 LangChain Tracing: Enabled")
        else:
            st.info("ℹ️ LangChain API Key: Optional")

        st.divider()

        # Model configuration
        st.subheader("🤖 Model Settings")

        # Model selection
        model_choice = st.selectbox(
            "Choose Model:", ["gpt-3.5-turbo", "gpt-4", "gpt-4-turbo-preview"], index=0
        )

        # Temperature slider
        temperature = st.slider(
            "Temperature (Creativity):",
            min_value=0.0,
            max_value=2.0,
            value=0.7,
            step=0.1,
        )

        st.divider()

        # Clear chat button
        if st.button("🗑️ Clear Chat History", use_container_width=True):
            st.session_state.messages = []
            st.session_state.memory.clear()
            st.rerun()

        # Debug info (only show in development or debug mode)
        if debug_mode or environment == "development":
            st.subheader("🐛 Debug Info")
            with st.expander("Configuration Details"):
                safe_config = config.get_config_dict()
                for key, value in safe_config.items():
                    if value is not None:
                        st.text(f"{key}: {value}")
                    else:
                        st.text(f"{key}: Not set")

    # Main chat interface
    chat_container = st.container()

    # Display chat history
    with chat_container:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    # Chat input
    if prompt := st.chat_input("Type your message here..."):
        # Check if API key is available and valid
        if not openai_api_key:
            st.error("❌ OpenAI API key is not configured")
            st.info("Please set the OPENAI_API_KEY environment variable")
            return

        if not config.validate_openai_key():
            st.error("❌ OpenAI API key appears to be invalid")
            st.info("Please check your OPENAI_API_KEY format")
            return

        # Add user message to chat history
        st.session_state.messages.append({"role": "user", "content": prompt})

        # Display user message
        with st.chat_message("user"):
            st.markdown(prompt)

        # Generate AI response
        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    # Initialize model with current settings
                    llm = ChatOpenAI(
                        temperature=temperature,
                        api_key=openai_api_key,
                        model=model_choice,
                    )

                    # Create prompt template
                    prompt_template = create_prompt_template()

                    # Prepare conversation history for the prompt
                    history = []
                    for msg in st.session_state.messages[
                        :-1
                    ]:  # Exclude the current message
                        if msg["role"] == "user":
                            history.append(HumanMessage(content=msg["content"]))
                        else:
                            history.append(AIMessage(content=msg["content"]))

                    # Create the chain with the prompt template
                    chain = prompt_template | llm

                    # Get response from the model
                    response = chain.invoke({"input": prompt, "history": history})

                    # Extract content from response
                    response_content = response.content

                    # Display the response
                    st.markdown(response_content)

                    # Add assistant response to chat history
                    st.session_state.messages.append(
                        {"role": "assistant", "content": response_content}
                    )

                except Exception as e:
                    error_msg = str(e)
                    st.error(f"An error occurred: {error_msg}")

                    # Provide more specific error guidance
                    if (
                        "authentication" in error_msg.lower()
                        or "api_key" in error_msg.lower()
                    ):
                        st.info(
                            "This appears to be an API key issue. Please verify your OpenAI API key."
                        )
                    elif "quota" in error_msg.lower() or "billing" in error_msg.lower():
                        st.info(
                            "This appears to be a quota or billing issue. Please check your OpenAI account."
                        )
                    elif "rate" in error_msg.lower():
                        st.info(
                            "Rate limit exceeded. Please wait a moment before trying again."
                        )
                    else:
                        st.info("Please check your internet connection and try again.")

                    # Log error in debug mode
                    if debug_mode:
                        st.error(f"Debug - Full error: {error_msg}")

    # Footer
    st.markdown("---")
    st.markdown(
        """
        <div style='text-align: center; color: #666;'>
            Built with ❤️ using Streamlit and LangChain
        </div>
        """,
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    main()
