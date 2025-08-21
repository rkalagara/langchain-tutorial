# Environment Configuration Guide

This document explains the comprehensive environment variable system implemented for the LangChain Chatbot application.

## Overview

The application now includes a robust environment configuration system that:
- Supports both development (.env files) and production (system environment variables)
- Provides automatic validation of required variables
- Offers fallback mechanisms for different deployment scenarios
- Includes detailed logging and debugging capabilities

## Files Added/Modified

### New Files
- `config/env_config.py` - Core environment configuration management
- `config/__init__.py` - Configuration package initialization
- `src/app_init.py` - Application initialization and health checks
- `scripts/validate_env.py` - Standalone environment validation script
- `.env.example` - Template for environment variables

### Modified Files
- `src/chat_mode_conversation.py` - Updated to use new configuration system
- `Dockerfile` - Updated to include config module and production settings
- `scripts/deploy.sh` - Enhanced deployment script with validation

## Environment Variables

### Required Variables
- `OPENAI_API_KEY` - Your OpenAI API key (get from https://platform.openai.com/api-keys)

### Optional Variables
- `LANGCHAIN_API_KEY` - LangChain API key for tracing (get from https://smith.langchain.com/)
- `LANGCHAIN_TRACING_V2` - Enable LangChain tracing (true/false, default: false)
- `LANGCHAIN_PROJECT` - LangChain project name (default: "langchain-chatbot")
- `ENVIRONMENT` - Application environment (development/production, default: "development")
- `DEBUG` - Enable debug mode (true/false, default: false)
- `PORT` - Server port (default: 8080)
- `HOST` - Server host (default: 0.0.0.0)

### Firebase Variables (Optional)
- `REACT_APP_API_KEY` - Firebase API key
- `REACT_APP_AUTH_DOMAIN` - Firebase auth domain
- `REACT_APP_PROJECT_ID` - Firebase project ID
- `REACT_APP_STORAGE_BUCKET` - Firebase storage bucket
- `REACT_APP_MESSAGING_SENDER_ID` - Firebase messaging sender ID
- `REACT_APP_APP_ID` - Firebase app ID

## Usage

### 1. Development Setup

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your actual values:
   ```bash
   OPENAI_API_KEY=sk-your-openai-api-key-here
   LANGCHAIN_API_KEY=your-langchain-key-here  # Optional
   DEBUG=true  # For development
   ```

3. Validate your environment:
   ```bash
   ./scripts/deploy.sh validate
   # or
   python scripts/validate_env.py --verbose
   ```

### 2. Local Development

Run the application locally:
```bash
./scripts/deploy.sh local
```

### 3. Docker Deployment

Build and run with Docker:
```bash
./scripts/deploy.sh docker
```

### 4. Production Deployment

For Cloud Run deployment:
```bash
./scripts/deploy.sh cloud-run
```

For Firebase Hosting:
```bash
./scripts/deploy.sh firebase
```

## Configuration Features

### Automatic Environment Detection
The system automatically detects and loads environment variables from multiple sources:
1. `.env` files in various locations (project root, /app/, etc.)
2. System environment variables
3. Cloud platform environment variables

### Validation System
- Validates required variables are present
- Checks OpenAI API key format
- Provides detailed error messages
- Shows configuration status in the UI

### Fallback Mechanisms
- Multiple .env file locations
- Graceful degradation when optional variables are missing
- Development vs production configurations

### Debug and Monitoring
- Comprehensive logging
- Debug mode with detailed configuration display
- Environment status in Streamlit sidebar
- Validation scripts for CI/CD

## Best Practices

### Development
- Use `.env` files for local development
- Enable `DEBUG=true` for detailed logging
- Use `ENVIRONMENT=development`

### Production
- Use cloud platform environment variables (not .env files)
- Set `ENVIRONMENT=production`
- Set `DEBUG=false`
- Use secure secret management systems

### Security
- Never commit `.env` files to version control
- Use `.env.example` for documentation
- Rotate API keys regularly
- Use least-privilege access for API keys

## Troubleshooting

### Common Issues

1. **"Missing required environment variables"**
   - Check that `OPENAI_API_KEY` is set
   - Run validation script to see which variables are missing

2. **"OpenAI API Key: Invalid format"**
   - Ensure key starts with `sk-`
   - Check for extra spaces or characters

3. **"Module not found" errors**
   - Make sure you're using the correct Python environment
   - Install requirements: `pip install -r requirements.txt`

### Validation Commands

```bash
# Basic validation
./scripts/deploy.sh validate

# Detailed validation
python scripts/validate_env.py --verbose

# Check specific environment
python scripts/validate_env.py --env production
```

### Debug Mode

Enable debug mode to see detailed configuration:
```bash
export DEBUG=true
# or add to .env file
echo "DEBUG=true" >> .env
```

## Migration from Old System

If you're migrating from the previous environment setup:

1. The old system with manual `.env` loading has been replaced
2. All environment variables work the same way
3. The new system provides better error handling and validation
4. No changes needed to your `.env` file contents

## Cloud Deployment Notes

### Google Cloud Run
Environment variables are automatically set during deployment:
```bash
gcloud run services update your-service \
  --update-env-vars OPENAI_API_KEY=your-key \
  --update-env-vars ENVIRONMENT=production
```

### Docker
Pass environment variables at runtime:
```bash
docker run -e OPENAI_API_KEY=your-key your-image
```

### Kubernetes
Use ConfigMaps and Secrets for environment variables.

## Support

For issues with the environment configuration system:
1. Run the validation script: `./scripts/deploy.sh validate`
2. Check the debug output in development mode
3. Review the logs in production deployments
4. Verify all required variables are set correctly
