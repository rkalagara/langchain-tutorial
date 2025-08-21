#!/bin/bash

# 🚀 Local Development Runner
# Quick script to run examples locally

set -e

echo "🚀 LangChain Tutorial Runner"
echo "=========================="

# Function to check if conda environment is active
check_environment() {
    if [[ -z "$CONDA_DEFAULT_ENV" ]]; then
        echo "⚠️  No conda environment active."
        echo "💡 Activate your environment first:"
        echo "   conda activate your-env-name"
        exit 1
    else
        echo "✅ Using conda environment: $CONDA_DEFAULT_ENV"
    fi
}

# Function to check if .env file exists
check_env_file() {
    if [[ ! -f ".env" ]]; then
        echo "⚠️  .env file not found!"
        echo "💡 Copy the template and add your API keys:"
        echo "   cp config/.env.example .env"
        echo "   nano .env"
        exit 1
    else
        echo "✅ Found .env file"
    fi
}

# Function to install dependencies
install_deps() {
    echo "📦 Installing dependencies..."
    pip install -r deployment/requirements.txt
    echo "✅ Dependencies installed"
}

# Function to run basic example
run_basic() {
    echo "🔧 Running basic chat model example..."
    cd src/
    python chat_model_basic.py
    cd ..
}

# Function to run streamlit app
run_streamlit() {
    echo "🌐 Starting Streamlit chatbot..."
    streamlit run src/chat_mode_conversation.py
}

# Function to test with docker
test_docker() {
    echo "🐳 Testing with Docker..."
    
    echo "   📦 Building Docker image..."
    docker build -f deployment/Dockerfile -t langchain-chatbot .
    
    echo "   🚀 Running container..."
    echo "   📍 Visit: http://localhost:8080"
    docker run -p 8080:8080 --env-file .env langchain-chatbot
}

# Main menu
show_menu() {
    echo ""
    echo "Choose an option:"
    echo "1) 🔧 Run basic example"
    echo "2) 🌐 Run Streamlit chatbot"
    echo "3) 📦 Install dependencies"
    echo "4) 🐳 Test with Docker"
    echo "5) 🚀 Deploy to Firebase"
    echo "6) ❌ Exit"
    echo ""
}

# Main execution
check_environment
check_env_file

while true; do
    show_menu
    read -p "Enter your choice [1-6]: " choice
    
    case $choice in
        1)
            run_basic
            ;;
        2)
            run_streamlit
            ;;
        3)
            install_deps
            ;;
        4)
            test_docker
            ;;
        5)
            echo "🚀 Running deployment script..."
            ./scripts/deploy.sh
            ;;
        6)
            echo "👋 Goodbye!"
            exit 0
            ;;
        *)
            echo "❌ Invalid option. Please choose 1-6."
            ;;
    esac
    
    echo ""
    read -p "Press Enter to continue..."
done
