import csv
import json
import logging
import math
from collections import Counter
from datetime import datetime
from enum import Enum
from pathlib import Path
from typing import Any

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

"""
Library of re-usable functionality.
"""


class AppConfig(BaseSettings):
    """Application configuration with environment variable support."""

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore",
        populate_by_name=True,
    )

    # Environment
    ENV: str = Field(default="development", validation_alias="APP_ENV")
    DEBUG: bool = Field(default=False, validation_alias="APP_DEBUG")

    # Application
    APP_NAME: str = Field(default="Python Base App")
    APP_VERSION: str = Field(default="0.1.0")

    # API
    API_HOST: str = Field(default="127.0.0.1")
    API_PORT: int = Field(default=8000)

    # Logging
    LOG_LEVEL: str = Field(default="INFO")
    LOG_FORMAT: str = Field(
        default="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
    )
    LOG_FILE: Path | None = Field(default=None)

    @field_validator("ENV")
    @classmethod
    def validate_env(cls, v: str) -> str:
        """Validate environment setting."""
        allowed = {"development", "testing", "production"}
        if v not in allowed:
            raise ValueError(f"ENV must be one of {allowed}")
        return v

    @field_validator("LOG_LEVEL")
    @classmethod
    def validate_log_level(cls, v: str) -> str:
        """Validate log level setting."""
        allowed = {"DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"}
        if v not in allowed:
            raise ValueError(f"LOG_LEVEL must be one of {allowed}")
        return v


class TextColor(Enum):
    """ANSI color codes for terminal output."""

    RED = "\033[91m"
    YELLOW = "\033[93m"
    GREEN = "\033[92m"
    PURPLE = "\033[95m"
    MAGENTA = "\033[35m"
    CYAN = "\033[96m"
    BLUE = "\033[94m"
    REGULAR = "\033[0m"


def setup_logging(config: AppConfig) -> None:
    """
    Configure logging based on application settings.

    Args:
        config: Application configuration object
    """
    log_handlers: list[logging.Handler] = []

    # Console handler
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(logging.Formatter(config.LOG_FORMAT))
    log_handlers.append(console_handler)

    # File handler if LOG_FILE is set
    if config.LOG_FILE:
        config.LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(config.LOG_FILE)
        file_handler.setFormatter(logging.Formatter(config.LOG_FORMAT))
        log_handlers.append(file_handler)

    # Configure root logger
    logging.basicConfig(
        level=getattr(logging, config.LOG_LEVEL), handlers=log_handlers, force=True
    )


def print_colored(text: str, color: TextColor) -> None:
    """
    Print colored text to the terminal.

    Args:
        text: Text to print
        color: Color to use
    """
    print(f"{color.value}{text}{TextColor.REGULAR.value}")


# Example usage
print_colored("Hello, World!", TextColor.RED)
print_colored("This is green text!", TextColor.GREEN)


def read_csv_file(file_path: str) -> list[dict[str, Any]]:
    """
    Read a CSV file and return a list of dictionaries.

    Args:
        file_path: Path to the CSV file

    Returns:
        List of dictionaries where each dict represents a row

    Raises:
        FileNotFoundError: If the file doesn't exist
        csv.Error: If the CSV file is malformed
    """
    data = []
    with open(file_path, encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            data.append(dict(row))
    return data


def load_json_config(file_path: str) -> dict[str, Any]:
    """
    Load and validate JSON configuration file.

    Args:
        file_path: Path to the JSON config file

    Returns:
        Dictionary containing the configuration

    Raises:
        FileNotFoundError: If the config file doesn't exist
        json.JSONDecodeError: If the JSON is invalid
        ValueError: If required fields are missing
    """
    try:
        with open(file_path, encoding="utf-8") as f:
            config_data: dict[str, Any] = json.load(f)

        # Validate required fields
        required_fields = {"CANDIDATE_ID"}
        missing_fields = required_fields - set(config_data.keys())
        if missing_fields:
            raise ValueError(f"Missing required fields in config: {missing_fields}")

        return config_data

    except FileNotFoundError:
        logging.error("Configuration file %s does not exist", file_path)
        raise
    except json.JSONDecodeError:
        logging.error("Error decoding %s. Ensure it is valid JSON", file_path)
        raise
    except Exception as e:
        logging.error("Unexpected error loading config: %s", e)
        raise


# Initialize global config
config = AppConfig()


def calculate_character_frequency(text: str) -> dict[str, int]:
    """
    Calculate the frequency of each character in the text.

    Args:
        text: Input text to analyze

    Returns:
        Dictionary mapping characters to their frequency counts
    """
    return dict(Counter(text))


def calculate_shannon_entropy(text: str) -> float:
    """
    Calculate Shannon entropy of text using log base 2.

    Args:
        text: Input text to analyze

    Returns:
        Shannon entropy in bits

    Raises:
        ValueError: If text is empty
    """
    if not text:
        raise ValueError("Text cannot be empty")

    # Calculate character frequencies
    char_counts = Counter(text)
    text_length = len(text)

    # Calculate entropy: -sum(p_i * log2(p_i))
    entropy = 0.0
    for count in char_counts.values():
        probability = count / text_length
        if probability > 0:  # Avoid log(0)
            entropy -= probability * math.log2(probability)

    return entropy


def analyze_text_entropy(text: str) -> dict[str, Any]:
    """
    Perform complete text entropy analysis.

    Args:
        text: Input text to analyze

    Returns:
        Dictionary containing entropy analysis results

    Raises:
        ValueError: If text is empty
    """
    if not text:
        raise ValueError("Text cannot be empty")

    # Calculate metrics
    entropy = calculate_shannon_entropy(text)
    char_frequency = calculate_character_frequency(text)
    text_length = len(text)
    unique_chars = len(char_frequency)

    return {
        "text": text,
        "entropy": round(entropy, 4),  # Round to 4 decimal places
        "character_frequency": char_frequency,
        "text_length": text_length,
        "unique_characters": unique_chars,
        "analysis_timestamp": datetime.utcnow().isoformat() + "Z",
    }
