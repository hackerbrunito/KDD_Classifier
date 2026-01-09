"""Configuration management using pydantic-settings.

This module handles all configuration for the KDD classifier project,
including model settings, dataset paths, and reproducibility parameters.
"""

from pathlib import Path
from typing import Literal

from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """Application settings with environment variable support.

    Configuration can be overridden via environment variables with the
    KDD_CLASSIFIER_ prefix (e.g., KDD_CLASSIFIER_MODEL_NAME).

    Attributes:
        model_name: Name of the Ollama model to use
        api_base: Ollama API base URL
        temperature: Sampling temperature (0.0 = deterministic)
        max_tokens: Maximum tokens in model response
        seed: Random seed for reproducibility
        dataset_url: URL to download KDD Cup 1999 dataset
        test_samples_per_class: Number of samples per class in test set
        project_root: Root directory of the project
        data_dir: Directory for storing datasets
        results_dir: Directory for storing evaluation results
        reports_dir: Directory for storing generated reports
    """

    model_config = SettingsConfigDict(
        env_prefix="KDD_CLASSIFIER_",
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",  # Ignore extra fields like ANTHROPIC_API_KEY
    )

    # Model configuration
    model_name: str = Field(
        default="ollama_chat/llama3.1:8b",
        description="Ollama model identifier for DSPy",
    )
    api_base: str = Field(
        default="http://localhost:11434",
        description="Ollama API base URL",
    )
    temperature: float = Field(
        default=0.0,
        ge=0.0,
        le=2.0,
        description="Sampling temperature (0.0 = deterministic, higher = more random)",
    )
    max_tokens: int = Field(
        default=500,
        ge=1,
        le=4096,
        description="Maximum tokens in model response",
    )

    # Reproducibility
    seed: int = Field(
        default=42,
        description="Random seed for reproducibility across all operations",
    )

    # Dataset configuration
    dataset_url: str = Field(
        default="https://kdd.ics.uci.edu/databases/kddcup99/kddcup.data_10_percent.gz",
        description="URL to download KDD Cup 1999 dataset (10% subset)",
    )
    test_samples_per_class: int = Field(
        default=50,
        ge=10,
        le=52,  # Limited by u2r class (only 52 samples available)
        description="Number of samples per class in balanced test set",
    )

    # Project paths (computed from project root)
    @property
    def project_root(self) -> Path:
        """Get the project root directory."""
        return Path(__file__).parent.parent.parent

    @property
    def data_dir(self) -> Path:
        """Get the data directory path."""
        return self.project_root / "data"

    @property
    def results_dir(self) -> Path:
        """Get the results directory path."""
        return self.project_root / "results"

    @property
    def reports_dir(self) -> Path:
        """Get the reports directory path."""
        return self.project_root / "reports"

    def get_model_slug(self) -> str:
        """Generate a clean model identifier for directory/file names.

        Converts model names to filesystem-safe slugs:
        - ollama_chat/llama3.1:8b → ollama_llama3.1_8b
        - anthropic/claude-3-haiku-20240307 → claude_haiku_3
        - google/gemini-1.5-pro → gemini_1.5_pro

        Returns:
            Clean model slug for directory names
        """
        model = self.model_name.lower()

        # Remove provider prefix
        if "/" in model:
            model = model.split("/", 1)[1]

        # Clean up common patterns
        model = model.replace("ollama_chat/", "")
        model = model.replace(":", "_")
        model = model.replace("-", "_")
        model = model.replace(".", "_")

        # Simplify model names
        if "claude_3_haiku" in model:
            return "claude_haiku_3"
        elif "claude_3_5_sonnet" in model:
            return "claude_sonnet_3_5"
        elif "claude_3_opus" in model:
            return "claude_opus_3"
        elif "llama3_1" in model or "llama3.1" in model:
            return "ollama_llama3_1_8b"
        elif "gemini_1_5_pro" in model or "gemini_1.5_pro" in model:
            return "gemini_1_5_pro"
        elif "gemini_1_5_flash" in model:
            return "gemini_1_5_flash"
        elif "gpt_4" in model:
            return "openai_gpt4"
        elif "gpt_3_5" in model:
            return "openai_gpt3_5"
        else:
            # Fallback: clean the model name
            return model[:30]  # Limit length

    @property
    def model_results_dir(self) -> Path:
        """Get results directory for current model."""
        return self.results_dir / self.get_model_slug()

    @property
    def model_prompts_dir(self) -> Path:
        """Get prompts directory for current model."""
        return self.reports_dir / "prompts" / self.get_model_slug()

    @property
    def raw_dataset_path(self) -> Path:
        """Get the path to the raw downloaded dataset."""
        return self.data_dir / "kddcup.data_10_percent.gz"

    @property
    def test_dataset_path(self) -> Path:
        """Get the path to the balanced test dataset."""
        return self.data_dir / "test_balanced.csv"

    # Self-consistency configuration
    self_consistency_samples: int = Field(
        default=5,
        ge=3,
        le=10,
        description="Number of samples for self-consistency voting",
    )
    self_consistency_temperature: float = Field(
        default=0.7,
        ge=0.0,
        le=2.0,
        description="Temperature for self-consistency sampling (higher = more diversity)",
    )

    # Few-shot configuration
    few_shot_examples_per_class: int = Field(
        default=2,
        ge=1,
        le=5,
        description="Number of demonstration examples per class for few-shot",
    )

    # Logging
    log_level: Literal["TRACE", "DEBUG", "INFO", "SUCCESS", "WARNING", "ERROR", "CRITICAL"] = Field(
        default="INFO",
        description="Logging level for loguru",
    )

    # XAI (Explainability) configuration
    save_prompts: bool = Field(
        default=True,
        description="Save example prompts for explainability (XAI traceability)",
    )
    num_prompt_samples: int = Field(
        default=5,
        ge=1,
        le=10,
        description="Number of prompt examples to save per technique (one per class)",
    )

    def ensure_directories(self) -> None:
        """Create all required directories if they don't exist."""
        for directory in [self.data_dir, self.results_dir, self.reports_dir]:
            directory.mkdir(parents=True, exist_ok=True)


# Global settings instance
settings = Settings()
