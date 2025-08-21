#!/bin/bash
# ============================================================================
# Deployment Script for LangChain Chatbot
# ============================================================================
# This script helps deploy the chatbot with proper environment variable handling
# for different deployment targets (local, Docker, Cloud Run, etc.)
#
# Usage:
#   ./scripts/deploy.sh local          # Run locally with conda
#   ./scripts/deploy.sh docker         # Build and run Docker container
#   ./scripts/deploy.sh cloud-run      # Deploy to Google Cloud Run
#   ./scripts/deploy.sh firebase       # Deploy static version to Firebase
#   ./scripts/deploy.sh validate       # Validate environment only
# ============================================================================

set -e  # Exit on any error

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Project configuration
PROJECT_NAME="langchain-chatbot"
DOCKER_IMAGE="gcr.io/chatbotbasic-b9085/${PROJECT_NAME}"
CLOUD_RUN_SERVICE="${PROJECT_NAME}"
CLOUD_RUN_REGION="us-central1"

# Functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}
# Validate environment before deployment
validate_environment() {
    log_info "Validating environment configuration..."
    
    if [ -f "scripts/validate_env.py" ]; then
        # Try conda environment first (most likely to work in our setup)
        if command -v conda &> /dev/null && [ -d "/Users/RKalag001@cable.comcast.com/MyWorkspace/.conda" ]; then
            /Users/RKalag001@cable.comcast.com/miniforge3/bin/conda run --prefix /Users/RKalag001@cable.comcast.com/MyWorkspace/.conda python scripts/validate_env.py
            if [ $? -eq 0 ]; then
                log_success "Environment validation passed"
                return 0
            else
                log_error "Environment validation failed"
                return 1
            fi
        elif command -v python &> /dev/null; then
            python scripts/validate_env.py
            if [ $? -eq 0 ]; then
                log_success "Environment validation passed"
                return 0
            else
                log_error "Environment validation failed"
                return 1
            fi
        else
            log_warning "Python/conda not found, skipping environment validation"
            return 0
        fi
    else
        log_warning "Validation script not found, skipping environment validation"
        return 0
    fi
}

# Deploy locally using conda environment
deploy_local() {
    log_info "Starting local deployment..."
    validate_environment || exit 1
    
    log_info "Starting Streamlit app with conda environment..."
    /Users/RKalag001@cable.comcast.com/miniforge3/bin/conda run --prefix /Users/RKalag001@cable.comcast.com/MyWorkspace/.conda streamlit run src/chat_mode_conversation.py \
        --server.port=8080 \
        --server.address=localhost \
        --server.headless=false
}

# Build and run Docker container
deploy_docker() {
    log_info "Starting Docker deployment..."
    
    # Build Docker image
    log_info "Building Docker image..."
    docker build -t ${PROJECT_NAME} .
    
    if [ $? -eq 0 ]; then
        log_success "Docker image built successfully"
    else
        log_error "Docker build failed"
        exit 1
    fi
    
    # Stop existing container if running
    docker stop ${PROJECT_NAME}-container 2>/dev/null || true
    docker rm ${PROJECT_NAME}-container 2>/dev/null || true
    
    # Run container
    log_info "Starting Docker container..."
    docker run -p 8080:8080 \
        --env-file .env \
        --name ${PROJECT_NAME}-container \
        ${PROJECT_NAME}
}

# Deploy to Google Cloud Run
deploy_cloud_run() {
    log_info "Starting Cloud Run deployment..."
    
    # Check if gcloud is installed
    if ! command -v gcloud &> /dev/null; then
        log_error "gcloud CLI is not installed. Please install it first."
        exit 1
    fi
    
    # Build and push image
    log_info "Building and pushing Docker image to Cloud Build..."
    gcloud builds submit --tag ${DOCKER_IMAGE} .
    
    if [ $? -eq 0 ]; then
        log_success "Image built and pushed successfully"
    else
        log_error "Cloud Build failed"
        exit 1
    fi
    
    # Get API key from .env file
    if [ -f .env ]; then
        OPENAI_API_KEY=$(grep "OPENAI_API_KEY=" .env | cut -d= -f2)
        LANGCHAIN_API_KEY=$(grep "LANGCHAIN_API_KEY=" .env | cut -d= -f2-)
    else
        log_error ".env file not found. Please create it with your API keys."
        exit 1
    fi
    
    # Deploy to Cloud Run with environment variables
    log_info "Deploying to Cloud Run..."
    gcloud run deploy ${CLOUD_RUN_SERVICE} \
        --image ${DOCKER_IMAGE} \
        --platform managed \
        --region ${CLOUD_RUN_REGION} \
        --allow-unauthenticated \
        --port 8080 \
        --set-env-vars "OPENAI_API_KEY=${OPENAI_API_KEY}" \
        --set-env-vars "LANGCHAIN_API_KEY=${LANGCHAIN_API_KEY}" \
        --set-env-vars "ENVIRONMENT=production" \
        --set-env-vars "DEBUG=false"
    
    if [ $? -eq 0 ]; then
        log_success "Deployed to Cloud Run successfully"
        SERVICE_URL=$(gcloud run services describe ${CLOUD_RUN_SERVICE} --region ${CLOUD_RUN_REGION} --format="value(status.url)")
        log_info "Your app is available at: ${SERVICE_URL}"
    else
        log_error "Cloud Run deployment failed"
        exit 1
    fi
}

# Deploy to Firebase Hosting
deploy_firebase() {
    log_info "Starting Firebase deployment..."
    
    # Check if firebase CLI is installed
    if ! command -v firebase &> /dev/null; then
        log_error "Firebase CLI is not installed. Please install it first: npm install -g firebase-tools"
        exit 1
    fi
    
    # Deploy to Firebase Hosting
    log_info "Deploying to Firebase Hosting..."
    firebase deploy --only hosting
    
    if [ $? -eq 0 ]; then
        log_success "Deployed to Firebase Hosting successfully"
    else
        log_error "Firebase deployment failed"
        exit 1
    fi
}

# Show usage information
show_usage() {
    echo "Usage: $0 {local|docker|cloud-run|firebase|validate}"
    echo ""
    echo "Commands:"
    echo "  local      - Run locally with conda environment"
    echo "  docker     - Build and run Docker container locally"
    echo "  cloud-run  - Deploy to Google Cloud Run"
    echo "  firebase   - Deploy static version to Firebase Hosting"
    echo "  validate   - Validate environment configuration only"
    echo ""
    echo "Examples:"
    echo "  $0 local"
    echo "  $0 docker"
    echo "  $0 cloud-run"
    echo "  $0 firebase"
    echo "  $0 validate"
}

# Main script logic
case "${1:-}" in
    local)
        deploy_local
        ;;
    docker)
        deploy_docker
        ;;
    cloud-run)
        deploy_cloud_run
        ;;
    firebase)
        deploy_firebase
        ;;
    validate)
        validate_environment
        ;;
    *)
        show_usage
        exit 1
        ;;
esac
