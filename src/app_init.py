"""
Application initialization and health check utilities.

Provides functions to verify that the application is properly configured
before starting the main Streamlit application.
"""

import streamlit as st
import sys
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from config import get_config, validate_environment, get_missing_variables


def check_environment_setup() -> bool:
    """
    Check if the environment is properly set up for the application.

    Returns:
        bool: True if environment is valid, False otherwise
    """
    return validate_environment()


def display_environment_errors():
    """Display environment configuration errors in Streamlit."""

    missing_vars = get_missing_variables()

    if missing_vars:
        st.error("❌ Environment Configuration Error")

        st.markdown("### Missing Required Environment Variables:")
        for var in missing_vars:
            st.markdown(f"- `{var}`")

        st.markdown("### How to Fix:")

        with st.expander("🔧 Setup Instructions", expanded=True):
            st.markdown("""
            **Option 1: Using .env file (Development)**
            1. Create a `.env` file in your project root
            2. Add the required variables:
            ```
            OPENAI_API_KEY=sk-your-openai-api-key
            ```
            3. Get your OpenAI API key from: https://platform.openai.com/api-keys
            
            **Option 2: Using Environment Variables (Production)**
            
            For local terminal:
            ```bash
            export OPENAI_API_KEY=sk-your-openai-api-key
            ```
            
            For Google Cloud Run:
            ```bash
            gcloud run services update YOUR_SERVICE \\
              --update-env-vars OPENAI_API_KEY=sk-your-openai-api-key
            ```
            
            **Option 3: Using Docker**
            ```bash
            docker run -e OPENAI_API_KEY=sk-your-openai-api-key your-image
            ```
            """)

        return False

    return True


def display_startup_info():
    """Display application startup information."""

    config = get_config()

    # Only show detailed info in development or debug mode
    if config.get("ENVIRONMENT") == "development" or config.get_bool("DEBUG"):
        with st.sidebar:
            with st.expander("🔍 System Info", expanded=False):
                st.text(f"Environment: {config.get('ENVIRONMENT', 'unknown')}")
                st.text(f"Debug Mode: {config.get_bool('DEBUG')}")

                # API Key status
                if config.get("OPENAI_API_KEY"):
                    st.text("OpenAI API: ✅ Configured")
                else:
                    st.text("OpenAI API: ❌ Missing")

                if config.get("LANGCHAIN_API_KEY"):
                    st.text("LangChain API: ✅ Configured")
                    if config.get_bool("LANGCHAIN_TRACING_V2"):
                        st.text("LangChain Tracing: ✅ Enabled")
                else:
                    st.text("LangChain API: ⚪ Optional")


def initialize_app() -> bool:
    """
    Initialize the application and check if it's ready to run.

    Returns:
        bool: True if app can start, False if there are configuration issues
    """

    # Check environment
    if not check_environment_setup():
        display_environment_errors()
        return False

    # Display startup info
    display_startup_info()

    return True


def get_app_config():
    """Get the application configuration object."""
    return get_config()
