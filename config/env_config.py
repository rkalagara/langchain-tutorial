"""
Environment Configuration Manager

This module handles loading and validating environment variables for the application.
It supports both development (.env files) and production (system environment variables) setups.
"""

import os
import sys
from pathlib import Path
from typing import Dict, List, Any
from dotenv import load_dotenv
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class EnvironmentConfig:
    """Centralized environment configuration management"""

    # Define required environment variables
    REQUIRED_VARS = [
        "OPENAI_API_KEY",
    ]

    # Define optional environment variables with defaults
    OPTIONAL_VARS = {
        "LANGCHAIN_API_KEY": None,
        "LANGCHAIN_TRACING_V2": "false",
        "LANGCHAIN_PROJECT": "langchain-chatbot",
        "ENVIRONMENT": "development",
        "DEBUG": "false",
        "PORT": "8080",
        "HOST": "0.0.0.0",
    }

    # Firebase configuration variables (optional)
    FIREBASE_VARS = {
        "REACT_APP_API_KEY": None,
        "REACT_APP_AUTH_DOMAIN": None,
        "REACT_APP_PROJECT_ID": None,
        "REACT_APP_STORAGE_BUCKET": None,
        "REACT_APP_MESSAGING_SENDER_ID": None,
        "REACT_APP_APP_ID": None,
    }

    def __init__(self):
        self.config = {}
        self.missing_required = []
        self.load_environment()

    def load_environment(self):
        """Load environment variables from various sources"""

        # 1. Try loading from .env files (development)
        self._load_from_env_files()

        # 2. Load from system environment variables (production)
        self._load_from_system_env()

        # 3. Validate required variables
        self._validate_required_vars()

        # 4. Set optional defaults
        self._set_optional_defaults()

        # 5. Log configuration status
        self._log_config_status()

    def _load_from_env_files(self):
        """Try to load from .env files in multiple locations"""

        # Get possible .env file locations
        env_paths = self._get_env_file_paths()

        for env_path in env_paths:
            if env_path.exists():
                logger.info(f"Loading environment from: {env_path}")
                load_dotenv(dotenv_path=env_path, override=False)
                break
        else:
            logger.info("No .env file found, relying on system environment variables")

    def _get_env_file_paths(self) -> List[Path]:
        """Get list of possible .env file locations"""

        paths = []

        # Current working directory
        paths.append(Path.cwd() / ".env")

        # Script's parent directory (for when running from src/)
        if hasattr(sys, "_getframe"):
            script_dir = Path(__file__).parent.parent
            paths.append(script_dir / ".env")

        # Docker container common locations
        paths.append(Path("/app/.env"))
        paths.append(Path("/workspace/.env"))

        # Project root (assuming this file is in config/)
        project_root = Path(__file__).parent.parent
        paths.append(project_root / ".env")

        return paths

    def _load_from_system_env(self):
        """Load configuration from system environment variables"""

        all_vars = {
            **{var: None for var in self.REQUIRED_VARS},
            **self.OPTIONAL_VARS,
            **self.FIREBASE_VARS,
        }

        for var in all_vars:
            value = os.getenv(var)
            if value is not None:
                self.config[var] = value

    def _validate_required_vars(self):
        """Validate that all required environment variables are present"""

        self.missing_required = []
        for var in self.REQUIRED_VARS:
            if var not in self.config or not self.config[var]:
                self.missing_required.append(var)

    def _set_optional_defaults(self):
        """Set default values for optional variables"""

        for var, default in self.OPTIONAL_VARS.items():
            if var not in self.config or self.config[var] is None:
                if default is not None:
                    self.config[var] = default

    def _log_config_status(self):
        """Log the current configuration status"""

        logger.info("Environment Configuration Status:")
        logger.info(f"- Environment: {self.get('ENVIRONMENT', 'unknown')}")
        logger.info(f"- Debug mode: {self.get_bool('DEBUG')}")

        # Log required variables (without values for security)
        for var in self.REQUIRED_VARS:
            status = (
                "✅ SET" if var in self.config and self.config[var] else "❌ MISSING"
            )
            logger.info(f"- {var}: {status}")

        # Log optional variables
        optional_set = sum(
            1 for var in self.OPTIONAL_VARS if var in self.config and self.config[var]
        )
        logger.info(
            f"- Optional variables set: {optional_set}/{len(self.OPTIONAL_VARS)}"
        )

        # Log Firebase variables
        firebase_set = sum(
            1 for var in self.FIREBASE_VARS if var in self.config and self.config[var]
        )
        logger.info(
            f"- Firebase variables set: {firebase_set}/{len(self.FIREBASE_VARS)}"
        )

    def get(self, key: str, default: Any = None) -> Any:
        """Get environment variable value"""
        return self.config.get(key, default)

    def get_bool(self, key: str, default: bool = False) -> bool:
        """Get environment variable as boolean"""
        value = self.get(key, str(default)).lower()
        return value in ("true", "1", "yes", "on")

    def get_int(self, key: str, default: int = 0) -> int:
        """Get environment variable as integer"""
        try:
            return int(self.get(key, default))
        except (ValueError, TypeError):
            return default

    def is_valid(self) -> bool:
        """Check if all required environment variables are present"""
        return len(self.missing_required) == 0

    def get_missing_vars(self) -> List[str]:
        """Get list of missing required variables"""
        return self.missing_required.copy()

    def get_config_dict(self) -> Dict[str, Any]:
        """Get complete configuration as dictionary (excluding sensitive values)"""
        safe_config = {}
        for key, value in self.config.items():
            if "KEY" in key or "SECRET" in key or "TOKEN" in key:
                safe_config[key] = "***" if value else None
            else:
                safe_config[key] = value
        return safe_config

    def validate_openai_key(self) -> bool:
        """Validate OpenAI API key format"""
        key = self.get("OPENAI_API_KEY")
        if not key:
            return False

        # Basic validation - OpenAI keys start with 'sk-'
        return key.startswith("sk-") and len(key) > 20

    def get_firebase_config(self) -> Dict[str, str]:
        """Get Firebase configuration as dictionary"""
        firebase_config = {}
        for var in self.FIREBASE_VARS:
            value = self.get(var)
            if value:
                # Remove REACT_APP_ prefix for cleaner config
                clean_key = var.replace("REACT_APP_", "").lower()
                firebase_config[clean_key] = value
        return firebase_config


# Global instance
env_config = EnvironmentConfig()


def get_config() -> EnvironmentConfig:
    """Get the global environment configuration instance"""
    return env_config


def validate_environment() -> bool:
    """Validate the current environment configuration"""
    return env_config.is_valid()


def get_missing_variables() -> List[str]:
    """Get list of missing required environment variables"""
    return env_config.get_missing_vars()


def get_safe_config() -> Dict[str, Any]:
    """Get safe configuration dictionary (no sensitive values)"""
    return env_config.get_config_dict()
