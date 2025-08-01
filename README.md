# 🤖 LangChain Tutorial Examples

A collection of practical examples demonstrating how to build AI applications using the LangChain framework with OpenAI's language models.

## 📋 Table of Contents

- [Overview](#overview)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Environment Setup](#environment-setup)
- [Examples](#examples)
  - [Basic Chat Model](#basic-chat-model)
  - [Interactive Streamlit Chatbot](#interactive-streamlit-chatbot)
- [Usage](#usage)
- [Project Structure](#project-structure)
- [Features](#features)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)

## 🎯 Overview

This repository contains hands-on examples for learning LangChain, a powerful framework for developing applications with large language models (LLMs). The examples progress from basic API calls to interactive web applications with conversation memory.

### What You'll Learn:
- How to integrate OpenAI's GPT models with LangChain
- Environment variable management for API keys
- Creating prompt templates and chains
- Building interactive chatbots with Streamlit
- Managing conversation memory and context

## 🔧 Prerequisites

- Python 3.8 or higher
- OpenAI API key
- LangChain API key (optional, for tracing)
- Basic knowledge of Python programming

## 📦 Installation

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd langchain-tutorial
```

### 2. Set Up Conda Environment
```bash
# Create a new conda environment
conda create -n langchain-env python=3.9

# Activate the environment
conda activate langchain-env
```

### 3. Install Required Packages
```bash
pip install langchain langchain-openai python-dotenv streamlit
```

## 🔑 Environment Setup

### 1. Create Environment File
Create a `.env` file in the project root directory:

```bash
touch .env
```

### 2. Add API Keys
Add the following to your `.env` file:

```properties
# Required: OpenAI API Key
OPENAI_API_KEY=your_openai_api_key_here

# Optional: LangChain API Key (for tracing and monitoring)
LANGCHAIN_API_KEY=your_langchain_api_key_here
LANGCHAIN_TRACING_V2=true
```

### 3. Get API Keys
- **OpenAI API Key**: Sign up at [OpenAI Platform](https://platform.openai.com/)
- **LangChain API Key**: Sign up at [LangSmith](https://smith.langchain.com/)

## 📚 Examples

### 1. Basic Chat Model (`chat_model_basic.py`)

A simple example demonstrating:
- Loading environment variables
- Initializing OpenAI chat model
- Making basic API calls
- Environment variable management with OS module

**Features:**
- ✅ Environment variable loading
- ✅ OpenAI API integration
- ✅ Basic prompt handling
- ✅ Error handling for missing API keys

**Run the example:**
```bash
python chat_model_basic.py
```

### 2. Interactive Streamlit Chatbot (`chat_mode_conversation.py`)

A full-featured web application demonstrating:
- Interactive chat interface
- Conversation memory and context
- LangChain prompt templates
- Model configuration options

**Features:**
- 🎨 Modern Streamlit UI
- 💬 Real-time chat interface
- 🧠 Conversation memory
- ⚙️ Configurable model settings
- 🔄 Message history persistence
- 🎛️ Temperature and model selection
- 🗑️ Clear chat functionality

**Run the application:**
```bash
streamlit run chat_mode_conversation.py
```

## 🚀 Usage

### Running the Basic Example

1. **Activate your conda environment:**
   ```bash
   conda activate langchain-env
   ```

2. **Set up your environment variables** (see Environment Setup section)

3. **Run the basic chat model:**
   ```bash
   python chat_model_basic.py
   ```

   Expected output:
   ```
   A large language model is a type of artificial intelligence system...
   ```

### Running the Streamlit Chatbot

1. **Ensure all dependencies are installed:**
   ```bash
   pip install streamlit langchain langchain-openai python-dotenv
   ```

2. **Start the Streamlit application:**
   ```bash
   streamlit run chat_mode_conversation.py
   ```

3. **Open your browser** to `http://localhost:8501`

4. **Start chatting** with the AI assistant!

## 📁 Project Structure

```
langchain-tutorial/
│
├── README.md                    # This file
├── .env                        # Environment variables (create this)
├── chat_model_basic.py         # Basic LangChain example
├── chat_mode_conversation.py   # Interactive Streamlit chatbot
└── requirements.txt            # Python dependencies (optional)
```

## ✨ Features

### Basic Chat Model Features:
- 🔐 Secure API key management
- 🔄 Environment variable loading
- 🤖 OpenAI GPT integration
- 📝 Simple prompt handling

### Streamlit Chatbot Features:
- 🎨 **Modern UI**: Clean, responsive chat interface
- 💬 **Real-time Chat**: Instant message exchange
- 🧠 **Memory**: Maintains conversation context
- ⚙️ **Configurable**: Choose models and adjust settings
- 🎛️ **Temperature Control**: Adjust response creativity
- 🗑️ **Clear History**: Reset conversations
- 📱 **Responsive**: Works on desktop and mobile
- 🛡️ **Error Handling**: Graceful error management

## 🔍 Troubleshooting

### Common Issues:

#### 1. Import Errors
```bash
ImportError: No module named 'langchain_openai'
```
**Solution:** Make sure you're in the correct conda environment and have installed all dependencies.

#### 2. API Key Issues
```bash
openai.error.AuthenticationError: Invalid API key
```
**Solution:** Check your `.env` file and ensure your OpenAI API key is correct.

#### 3. VS Code Python Interpreter
If VS Code shows import errors but the code runs in terminal:
- Press `Cmd+Shift+P` (macOS) or `Ctrl+Shift+P` (Windows/Linux)
- Type "Python: Select Interpreter"
- Choose your conda environment path

#### 4. Environment Activation
```bash
conda: command not found
```
**Solution:** Initialize conda in your shell:
```bash
conda init zsh  # or bash, depending on your shell
```

### Getting Help:
1. Check the [LangChain Documentation](https://python.langchain.com/)
2. Review [OpenAI API Documentation](https://platform.openai.com/docs)
3. Check [Streamlit Documentation](https://docs.streamlit.io/)

## 🛠️ Development

### Adding New Examples

1. Create a new Python file in the project directory
2. Follow the existing pattern for environment variable loading
3. Add documentation and comments
4. Update this README with the new example

### Dependencies

Core dependencies:
- `langchain`: Main framework for LLM applications
- `langchain-openai`: OpenAI integration for LangChain
- `python-dotenv`: Environment variable management
- `streamlit`: Web application framework
- `os`: Built-in Python module for system operations

## 📄 License

This project is for educational purposes. Please ensure you comply with OpenAI's usage policies and terms of service.

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Add your example with proper documentation
4. Test your code
5. Submit a pull request

## 📞 Support

For questions or issues:
1. Check the troubleshooting section above
2. Review the official documentation links
3. Create an issue in the repository

---

**Happy coding with LangChain! 🚀**

*Built with ❤️ using LangChain, OpenAI, and Streamlit*
