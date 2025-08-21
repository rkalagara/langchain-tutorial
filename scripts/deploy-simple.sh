#!/bin/bash

# 🚀 Simplified Firebase Deployment (No Cloud Run)
# This script deploys only to Firebase Hosting

set -e

echo "🚀 Starting Simplified Firebase Deployment..."
echo "=============================================="

# Configuration
PROJECT_ID="chatbotbasic-b9085"

# Check if Firebase CLI is installed
if ! command -v firebase &> /dev/null; then
    echo "📦 Installing Firebase CLI..."
    npm install -g firebase-tools
fi

echo "✅ Firebase CLI ready!"

# Login to Firebase
echo "🔐 Logging into Firebase..."
firebase login --no-localhost

# Use the correct project
echo "🔧 Setting Firebase project..."
firebase use $PROJECT_ID

# Create a simple build
echo "📦 Creating build..."
mkdir -p dist
cp -r public/* dist/ 2>/dev/null || echo "No public files to copy"

# Update firebase.json for simple hosting (no Cloud Run)
cat > firebase.json << 'EOF'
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
        "destination": "/index.html"
      }
    ]
  }
}
EOF

# Deploy to Firebase Hosting
echo "🌐 Deploying to Firebase Hosting..."
firebase deploy --only hosting

echo "=============================================="
echo "🎉 Simplified Deployment Complete!"
echo "=============================================="
echo "🌐 Your site: https://$PROJECT_ID.firebaseapp.com"
echo ""
echo "📝 Note: This is a static deployment."
echo "   For the full Streamlit app, you'll need Cloud Run setup."
echo ""
