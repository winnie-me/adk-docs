"""
Settings configuration using Pydantic Settings.
Supports environment-specific configuration via .env files.
"""

import logging
import os
from pathlib import Path
from typing import Optional

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict

# Configure logging for this module
logger = logging.getLogger(__name__)


class Settings(BaseSettings):
    """
    Application settings with environment-specific configuration.

    Settings variables are loaded from settings.{ENVIRONMENT} files based on ENVIRONMENT setting:
    - ENVIRONMENT=local -> config/settings.local
    - ENVIRONMENT=dev -> config/settings.dev
    - ENVIRONMENT=prod -> config/settings.prod

    If ENVIRONMENT is not set, defaults to 'local'.
    """

    model_config = SettingsConfigDict(
        case_sensitive=False,
        env_file="config/settings.local",  # Default settings file
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # Environment configuration
    environment: str = Field(
        default="local", description="Current environment (local, dev, prod)"
    )

    # Application configuration
    app_name: str = Field(default="mtpl-streaming", description="Application name")

    # Agent configuration
    agent_app_name: str = Field(
        default="demo_app", description="Agent application name for Google ADK"
    )

    # Speech configuration
    # For voice & language selection, refer to: https://cloud.google.com/text-to-speech/docs/chirp3-hd
    speech_voice_name: str = Field(
        default="Fenrir", description="Speech synthesis voice name"
    )

    speech_language_code: str = Field(
        default="ko-KR", description="Speech language code"
    )

    # Agent configuration
    chat_agent: str = Field(default="base", description="Chat Agent")

    supervisor_agent: str = Field(default="base", description="Supervisor Agent")

    # Model configuration
    speech_to_speech_model_on_vertexai: str = Field(
        default="gemini-live-2.5-flash",
        description="Speech to Speech model on Vertex AI",
    )

    speech_to_speech_model_on_aistudio: str = Field(
        default="gemini-live-2.5-flash-preview",
        description="Speech to Speech model on AI Studio",
    )

    text_to_text_model_on_vertexai: str = Field(
        default="gemini-2.5-flash", description="Text to Text model on Vertex AI"
    )

    text_to_text_model_on_aistudio: str = Field(
        default="gemini-2.5-flash", description="Text to Text model on AI Studio"
    )

    thinking_budget : int = Field(
        default=-1, description="thinking budget for text model"
    )
    
    # Vertex AI configuration
    google_genai_use_vertexai: bool = Field(
        default=True, description="Whether to use Vertex AI"
    )

    # Google Cloud configuration
    google_cloud_project_number: str = Field(
        description="Google Cloud project Number for Vertex AI"
    )

    google_cloud_location: str = Field(description="Vertex AI location/region")

    # Vertex AI Endpoint configuration
    vertex_endpoint_id: str = Field(description="Vertex AI Endpoint ID")

    # Vector Search configuration
    vector_search_api_endpoint: str = Field(description="Vector Search API endpoint")

    vector_search_index_endpoint: str = Field(
        description="Vector Search index endpoint"
    )
    vector_search_deployed_index_id: str = Field(
        description="Vector Search deployed index ID"
    )

    # Langfuse configuration
    use_langfuse: bool = Field(
        default=True, description="Whether to enable Langfuse logging"
    )

    langfuse_public_key: Optional[str] = Field(
        default=None, description="Langfuse public key"
    )

    langfuse_secret_key: Optional[str] = Field(
        default=None, description="Langfuse secret key"
    )

    langfuse_host: str = Field(
        default="http://localhost:3000", description="Langfuse host URL"
    )

    # CORS configuration
    cors_allow_origins: list[str] = Field(
        default=["*"], description="CORS allowed origins"
    )

    cors_allow_credentials: bool = Field(
        default=True, description="CORS allow credentials"
    )

    cors_allow_methods: list[str] = Field(
        default=["*"], description="CORS allowed methods"
    )

    cors_allow_headers: list[str] = Field(
        default=["*"], description="CORS allowed headers"
    )

    # Static files configuration
    static_dir: str = Field(default="static", description="Static files directory")

    # Logging configuration
    log_level: str = Field(default="INFO", description="Logging level")

    log_format: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
        description="Logging format",
    )

    @property
    def is_development(self) -> bool:
        """Check if running in development environment"""
        return self.environment in ["local", "dev"]

    @property
    def is_production(self) -> bool:
        """Check if running in production environment"""
        return self.environment == "prod"

    @property
    def static_path(self) -> Path:
        """Get static files path"""
        return Path(self.static_dir)


def create_settings() -> Settings:
    """
    Create settings instance with dynamic environment file loading.

    This function loads the appropriate environment file based on the ENVIRONMENT
    variable and then creates the Settings instance.
    """
    # Get environment name
    env_name = os.getenv("ENVIRONMENT", "local")
    env_file_path = f"config/settings.{env_name}"

    # Check if the environment file exists
    if not Path(env_file_path).exists():
        logger.warning(f"Environment file {env_file_path} not found, using defaults")
        env_file_path = "config/settings.local"

    # Create settings with the appropriate env file
    return Settings(_env_file=env_file_path)
