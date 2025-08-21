#!/usr/bin/env python3
"""
Environment Validation Script

This script validates the environment configuration for the LangChain Chatbot application.
It can be run standalone to check if all required environment variables are properly set.

Usage:
    python scripts/validate_env.py

    # For detailed output:
    python scripts/validate_env.py --verbose

    # To check specific environment:
    python scripts/validate_env.py --env production
"""

import sys
import argparse
from pathlib import Path

# Add parent directory to path for imports
sys.path.append(str(Path(__file__).parent.parent))

from config import get_config, validate_environment, get_missing_variables


def main():
    parser = argparse.ArgumentParser(description="Validate environment configuration")
    parser.add_argument(
        "--verbose", "-v", action="store_true", help="Show detailed output"
    )
    parser.add_argument(
        "--env", choices=["development", "production"], help="Target environment"
    )

    args = parser.parse_args()

    print("🔍 LangChain Chatbot - Environment Validation")
    print("=" * 50)

    # Get configuration
    config = get_config()

    # Check target environment
    current_env = config.get("ENVIRONMENT", "development")
    if args.env and args.env != current_env:
        print(
            f"⚠️  Warning: Target environment is {args.env}, but current environment is {current_env}"
        )

    print(f"Environment: {current_env}")
    print()

    # Validate environment
    is_valid = validate_environment()

    if is_valid:
        print("✅ Environment validation PASSED")
        print("All required environment variables are properly configured.")
    else:
        print("❌ Environment validation FAILED")
        missing = get_missing_variables()
        print(f"Missing required variables: {', '.join(missing)}")
        print()
        print("Please set the following environment variables:")
        for var in missing:
            print(f"  - {var}")

    print()

    # Show API key validation
    print("🔑 API Key Validation:")

    # OpenAI API Key
    if config.get("OPENAI_API_KEY"):
        if config.validate_openai_key():
            print("  ✅ OpenAI API Key: Valid format")
        else:
            print("  ⚠️  OpenAI API Key: Invalid format (should start with 'sk-')")
    else:
        print("  ❌ OpenAI API Key: Not set")

    # LangChain API Key
    if config.get("LANGCHAIN_API_KEY"):
        print("  ✅ LangChain API Key: Present")
        if config.get_bool("LANGCHAIN_TRACING_V2"):
            print("  📊 LangChain Tracing: Enabled")
    else:
        print("  ℹ️  LangChain API Key: Not set (optional)")

    print()

    # Firebase configuration
    firebase_config = config.get_firebase_config()
    if firebase_config:
        print("🔥 Firebase Configuration:")
        firebase_vars_set = len([k for k, v in firebase_config.items() if v])
        print(f"  Variables set: {firebase_vars_set}/6")
        if args.verbose:
            for key, value in firebase_config.items():
                status = "✅" if value else "❌"
                print(f"  {status} {key}: {'Set' if value else 'Not set'}")
    else:
        print("🔥 Firebase Configuration: Not configured")

    print()

    # Show detailed configuration if verbose
    if args.verbose:
        print("📋 Detailed Configuration:")
        safe_config = config.get_config_dict()
        for key, value in sorted(safe_config.items()):
            if value is not None:
                display_value = (
                    value if not ("KEY" in key or "SECRET" in key) else "***"
                )
                print(f"  {key}: {display_value}")
            else:
                print(f"  {key}: Not set")

    print()

    # Show recommendations
    print("💡 Recommendations:")

    if not config.get("LANGCHAIN_API_KEY"):
        print(
            "  - Consider setting LANGCHAIN_API_KEY for better tracing and monitoring"
        )

    if current_env == "development" and not config.get_bool("DEBUG"):
        print("  - Consider enabling DEBUG=true for development environment")

    if current_env == "production" and config.get_bool("DEBUG"):
        print("  - Consider disabling DEBUG for production environment")

    # Exit with appropriate code
    sys.exit(0 if is_valid else 1)


if __name__ == "__main__":
    main()
