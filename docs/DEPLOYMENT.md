# 🚀 Firebase Deployment Guide for LangChain Chatbot

This guide will walk you through deploying your Streamlit LangChain chatbot to Firebase Hosting.

## 📋 Prerequisites

Before deploying, ensure you have:
- ✅ A Firebase project (you already have `chatbotbasic-b9085`)
- ✅ Firebase CLI installed
- ✅ Your Streamlit app working locally
- ✅ Environment variables configured

## 🛠️ Deployment Options

### Option 1: Firebase Hosting with Cloud Run (Recommended)
This approach uses Firebase Hosting with Google Cloud Run for the Streamlit app.

### Option 2: Firebase Functions (Alternative)
Deploy as Firebase Functions (requires modifications to your Streamlit app).

---

## 🎯 Option 1: Firebase Hosting + Cloud Run Deployment

### Step 1: Install Firebase CLI

```bash
# Install Firebase CLI globally
npm install -g firebase-tools

# Verify installation
firebase --version
```

### Step 2: Login to Firebase

```bash
# Login to your Firebase account
firebase login

# Select your project
firebase use chatbotbasic-b9085
```

### Step 3: Prepare Your App for Deployment

#### 3.1 Create a Dockerfile

Create a `Dockerfile` in your project root:

```dockerfile
FROM python:3.9-slim

# Set working directory
WORKDIR /app

# Copy requirements first for better caching
COPY requirements.txt .

# Install Python dependencies
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

# Expose port
EXPOSE 8080

# Set environment variable for Streamlit
ENV STREAMLIT_SERVER_PORT=8080
ENV STREAMLIT_SERVER_ADDRESS=0.0.0.0

# Run the application
CMD ["streamlit", "run", "chat_mode_conversation.py", "--server.port=8080", "--server.address=0.0.0.0"]
```

#### 3.2 Create requirements.txt

```txt
streamlit==1.28.1
langchain==0.0.354
langchain-openai==0.0.2
python-dotenv==1.0.0
requests==2.31.0
```

#### 3.3 Create .dockerignore

```
.git
.env
__pycache__
*.pyc
.vscode
README.md
.gitignore
```

### Step 4: Deploy to Google Cloud Run

#### 4.1 Enable Required APIs

```bash
# Enable Cloud Run API
gcloud services enable run.googleapis.com

# Enable Container Registry API
gcloud services enable containerregistry.googleapis.com
```

#### 4.2 Build and Deploy Container

```bash
# Set your project ID
export PROJECT_ID=chatbotbasic-b9085

# Build the container image
gcloud builds submit --tag gcr.io/$PROJECT_ID/langchain-chatbot

# Deploy to Cloud Run
gcloud run deploy langchain-chatbot \
  --image gcr.io/$PROJECT_ID/langchain-chatbot \
  --platform managed \
  --region us-central1 \
  --allow-unauthenticated \
  --port 8080 \
  --set-env-vars="OPENAI_API_KEY=your_openai_key_here,LANGCHAIN_API_KEY=your_langchain_key_here"
```

### Step 5: Configure Firebase Hosting

#### 5.1 Initialize Firebase Hosting

```bash
# Initialize Firebase in your project
firebase init hosting

# When prompted:
# - Choose "Use an existing project"
# - Select "chatbotbasic-b9085"
# - Set public directory to "public" (we'll create this)
# - Configure as single-page app: No
# - Set up automatic builds: No
```

#### 5.2 Create firebase.json

```json
{
  "hosting": {
    "public": "public",
    "ignore": [
      "firebase.json",
      "**/.*",
      "**/node_modules/**"
    ],
    "rewrites": [
      {
        "source": "**",
        "run": {
          "serviceId": "langchain-chatbot",
          "region": "us-central1"
        }
      }
    ]
  }
}
```

#### 5.3 Create public directory and index.html

```bash
mkdir public
```

Create `public/index.html`:

```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>LangChain Chatbot</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            text-align: center;
            padding: 50px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            min-height: 100vh;
            margin: 0;
        }
        .container {
            max-width: 600px;
            margin: 0 auto;
            background: rgba(255, 255, 255, 0.1);
            padding: 40px;
            border-radius: 20px;
            backdrop-filter: blur(10px);
        }
        .loading {
            font-size: 18px;
            margin: 20px 0;
        }
        .spinner {
            border: 4px solid rgba(255, 255, 255, 0.3);
            border-radius: 50%;
            border-top: 4px solid white;
            width: 50px;
            height: 50px;
            animation: spin 1s linear infinite;
            margin: 20px auto;
        }
        @keyframes spin {
            0% { transform: rotate(0deg); }
            100% { transform: rotate(360deg); }
        }
    </style>
</head>
<body>
    <div class="container">
        <h1>🤖 LangChain Chatbot</h1>
        <div class="spinner"></div>
        <div class="loading">Loading your AI assistant...</div>
        <p>If this page doesn't redirect automatically, the chatbot is starting up. Please wait a moment.</p>
    </div>
    
    <script>
        // Redirect to the Streamlit app after a short delay
        setTimeout(() => {
            window.location.href = '/';
        }, 3000);
    </script>
</body>
</html>
```

### Step 6: Deploy to Firebase

```bash
# Deploy to Firebase Hosting
firebase deploy --only hosting

# Your app will be available at:
# https://chatbotbasic-b9085.firebaseapp.com
```

---

## 🔐 Environment Variables Setup

### For Cloud Run Deployment:

```bash
# Update Cloud Run service with environment variables
gcloud run services update langchain-chatbot \
  --region us-central1 \
  --set-env-vars="OPENAI_API_KEY=${OPENAI_API_KEY},LANGCHAIN_API_KEY=${LANGCHAIN_API_KEY}"
```

### Using Secret Manager (More Secure):

```bash
# Create secrets
echo -n "your_openai_api_key" | gcloud secrets create openai-api-key --data-file=-
echo -n "your_langchain_api_key" | gcloud secrets create langchain-api-key --data-file=-

# Update Cloud Run to use secrets
gcloud run services update langchain-chatbot \
  --region us-central1 \
  --set-secrets="OPENAI_API_KEY=openai-api-key:latest,LANGCHAIN_API_KEY=langchain-api-key:latest"
```

---

## 🎯 Option 2: Firebase Functions (Alternative)

### Step 1: Modify Your App for Functions

Create `main.py` for Firebase Functions:

```python
from firebase_functions import https_fn
import streamlit as st
from streamlit.web import cli as stcli
import sys
import os

@https_fn.on_request()
def streamlit_app(req: https_fn.Request) -> https_fn.Response:
    # Set Streamlit configuration
    sys.argv = ["streamlit", "run", "chat_mode_conversation.py"]
    
    # Run Streamlit
    stcli.main()
    
    return https_fn.Response("Streamlit app running")
```

### Step 2: Deploy Functions

```bash
# Initialize Firebase Functions
firebase init functions

# Deploy
firebase deploy --only functions
```

---

## 📊 Monitoring and Troubleshooting

### View Logs

```bash
# Cloud Run logs
gcloud run services logs read langchain-chatbot --region us-central1

# Firebase Hosting logs
firebase hosting:channel:open --project chatbotbasic-b9085
```

### Common Issues and Solutions

#### 1. **Port Configuration**
- Ensure your Streamlit app runs on port 8080
- Update `config.toml` if needed:

```toml
[server]
port = 8080
address = "0.0.0.0"
```

#### 2. **Environment Variables**
- Verify secrets are properly set in Cloud Run
- Check logs for missing environment variables

#### 3. **Memory Limits**
```bash
# Increase memory for Cloud Run
gcloud run services update langchain-chatbot \
  --memory 1Gi \
  --region us-central1
```

#### 4. **Cold Starts**
- Consider keeping the service warm with scheduled requests
- Use minimum instances setting:

```bash
gcloud run services update langchain-chatbot \
  --min-instances 1 \
  --region us-central1
```

---

## 🔧 Local Testing Before Deployment

### Test with Docker Locally

```bash
# Build the image
docker build -t langchain-chatbot .

# Run locally
docker run -p 8080:8080 \
  -e OPENAI_API_KEY="your_key" \
  -e LANGCHAIN_API_KEY="your_key" \
  langchain-chatbot

# Visit http://localhost:8080
```

### Test Firebase Emulator

```bash
# Install emulator
firebase setup:emulators:hosting

# Start emulator
firebase emulators:start --only hosting

# Visit http://localhost:5000
```

---

## 📝 Final Checklist

- [ ] Firebase CLI installed and authenticated
- [ ] Docker image builds successfully
- [ ] Environment variables configured
- [ ] Cloud Run service deployed
- [ ] Firebase Hosting configured
- [ ] Custom domain configured (optional)
- [ ] SSL certificate active
- [ ] Monitoring and logging set up

---

## 🌐 Custom Domain (Optional)

```bash
# Add custom domain
firebase hosting:sites:create your-custom-domain

# Configure DNS
# Add CNAME record: your-domain.com -> chatbotbasic-b9085.firebaseapp.com

# Update firebase.json
{
  "hosting": {
    "site": "your-custom-domain",
    "public": "public",
    "rewrites": [...]
  }
}
```

---

## 🎉 Congratulations!

Your LangChain chatbot should now be live at:
- **Firebase Hosting URL**: `https://chatbotbasic-b9085.firebaseapp.com`
- **Cloud Run URL**: (provided after deployment)

The combination of Firebase Hosting + Cloud Run gives you:
- ✅ Global CDN
- ✅ SSL certificates
- ✅ Custom domains
- ✅ Scalable backend
- ✅ Pay-per-use pricing
