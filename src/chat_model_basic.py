from langchain_openai import ChatOpenAI
from dotenv import load_dotenv
import os

# Load environment variables from .env file in project root
load_dotenv(dotenv_path="../.env")

# Alternatively, you can explicitly specify the .env file path
# load_dotenv(dotenv_path='../.env')

# Get API keys from environment variables
openai_api_key = os.getenv("OPENAI_API_KEY")
langchain_api_key = os.getenv("LANGCHAIN_API_KEY")

# Set LangChain API key if available
if langchain_api_key:
    os.environ["LANGCHAIN_API_KEY"] = langchain_api_key

# Initialize the chat model with a specified temperature
# The API key will be automatically picked up from the environment
chat = ChatOpenAI(temperature=0, api_key=openai_api_key)
result = chat.invoke("What is a large language model?")
print(result.content)
