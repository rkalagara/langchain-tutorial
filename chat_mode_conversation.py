import streamlit as st
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.schema import HumanMessage, AIMessage
from langchain.memory import ConversationBufferMemory
from langchain.chains import ConversationChain

# Load environment variables from .env file
load_dotenv()

# Get API keys from environment variables
openai_api_key = os.getenv("OPENAI_API_KEY")
langchain_api_key = os.getenv("LANGCHAIN_API_KEY")

# Set LangChain API key if available
if langchain_api_key:
    os.environ["LANGCHAIN_API_KEY"] = langchain_api_key

# Streamlit page configuration
st.set_page_config(page_title="LangChain Chatbot", page_icon="🤖", layout="wide")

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
    st.title("🤖 LangChain Chatbot with Streamlit")
    st.markdown("---")
    st.markdown("*Powered by OpenAI GPT and LangChain Framework*")

    # Sidebar for configuration
    with st.sidebar:
        st.header("⚙️ Configuration")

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

        # Clear chat button
        if st.button("🗑️ Clear Chat History"):
            st.session_state.messages = []
            st.session_state.memory.clear()
            st.rerun()

        # API key status
        if openai_api_key:
            st.success("✅ OpenAI API Key Loaded")
        else:
            st.error("❌ OpenAI API Key Missing")
            st.info("Please add OPENAI_API_KEY to your .env file")

    # Main chat interface
    chat_container = st.container()

    # Display chat history
    with chat_container:
        for message in st.session_state.messages:
            with st.chat_message(message["role"]):
                st.markdown(message["content"])

    # Chat input
    if prompt := st.chat_input("Type your message here..."):
        # Check if API key is available
        if not openai_api_key:
            st.error("Please set your OpenAI API key in the .env file")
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
                    st.error(f"An error occurred: {str(e)}")
                    st.info("Please check your API key and internet connection.")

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
