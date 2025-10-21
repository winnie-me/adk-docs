"""
Configuration package for mtpl-streaming project.
Provides centralized settings management using Pydantic Settings and environment variable loading.

This package combines two configuration approaches:
1. Pydantic Settings: Loads configuration from settings.{environment} files
2. load_dotenv: Loads environment variables from .env.{environment} files

Environment files are loaded based on the ENVIRONMENT variable:
- ENVIRONMENT=local -> .env.local and config/settings.local
- ENVIRONMENT=dev -> .env.dev and config/settings.dev
- ENVIRONMENT=prod -> .env.prod and config/settings.prod
"""

import os

from dotenv import load_dotenv

from .settings import create_settings

# Load environment variables from .env.{environment} file
# The environment file is determined by settings.environment
env_name = os.getenv("ENVIRONMENT", "local")
load_dotenv(dotenv_path=f"config/.env.{env_name}")

# Create a global settings instance with dynamic environment file loading
# This loads configuration from settings.{environment} files
settings = create_settings()

__all__ = ["settings"]
