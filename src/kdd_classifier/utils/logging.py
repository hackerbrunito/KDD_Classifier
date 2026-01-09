"""Logging configuration using loguru.

This module configures structured logging for the entire application,
enabling detailed tracing of predictions, errors, and performance metrics.
"""

import sys
from pathlib import Path

from loguru import logger

from kdd_classifier.config import settings


def setup_logging(
    log_file: Path | None = None,
    log_level: str | None = None,
    rotation: str = "10 MB",
    retention: str = "1 week",
    colorize: bool = True,
) -> None:
    """Configure loguru logger with appropriate handlers.

    This function sets up logging for both console output (with colors)
    and file output (for persistence and analysis). Logs are structured
    to facilitate post-processing for report generation.

    Args:
        log_file: Path to log file. If None, logs only to console.
        log_level: Logging level (TRACE, DEBUG, INFO, etc.). Uses settings.log_level if None.
        rotation: When to rotate log file (e.g., "10 MB", "1 day")
        retention: How long to keep old log files
        colorize: Whether to colorize console output

    Example:
        >>> setup_logging(log_file=Path("logs/classifier.log"), log_level="DEBUG")
        >>> logger.info("Classifier initialized")
    """
    # Remove default handler
    logger.remove()

    # Use configured log level if not specified
    if log_level is None:
        log_level = settings.log_level

    # Console handler with color support
    console_format = (
        "<green>{time:YYYY-MM-DD HH:mm:ss}</green> | "
        "<level>{level: <8}</level> | "
        "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> | "
        "<level>{message}</level>"
    )

    logger.add(
        sys.stderr,
        format=console_format,
        level=log_level,
        colorize=colorize,
        backtrace=True,
        diagnose=True,
    )

    # File handler (if specified)
    if log_file is not None:
        log_file.parent.mkdir(parents=True, exist_ok=True)

        file_format = (
            "{time:YYYY-MM-DD HH:mm:ss.SSS} | "
            "{level: <8} | "
            "{name}:{function}:{line} | "
            "{message}"
        )

        logger.add(
            log_file,
            format=file_format,
            level=log_level,
            rotation=rotation,
            retention=retention,
            compression="zip",
            backtrace=True,
            diagnose=True,
            enqueue=True,  # Thread-safe logging
        )

    logger.info(f"Logging configured with level: {log_level}")
    if log_file:
        logger.info(f"Logging to file: {log_file}")


def log_prediction(
    technique: str,
    sample_id: int,
    ground_truth: str,
    prediction: str,
    correct: bool,
    reasoning: str | None = None,
    confidence: float | None = None,
) -> None:
    """Log a classification prediction in a structured format.

    This function logs predictions in a way that facilitates later analysis
    and report generation. Each prediction is logged with all relevant context.

    Args:
        technique: Name of the prompting technique used
        sample_id: ID of the sample being classified
        ground_truth: True label of the sample
        prediction: Predicted label
        correct: Whether the prediction was correct
        reasoning: Optional reasoning text (for CoT)
        confidence: Optional confidence score (for self-consistency)

    Example:
        >>> log_prediction(
        ...     technique="zero_shot",
        ...     sample_id=42,
        ...     ground_truth="dos",
        ...     prediction="dos",
        ...     correct=True
        ... )
    """
    log_data = {
        "technique": technique,
        "sample_id": sample_id,
        "ground_truth": ground_truth,
        "prediction": prediction,
        "correct": correct,
    }

    if reasoning is not None:
        log_data["reasoning"] = reasoning

    if confidence is not None:
        log_data["confidence"] = confidence

    # Use structured logging
    logger.bind(**log_data).info(
        f"[{technique}] Sample {sample_id}: {ground_truth} -> {prediction} "
        f"({'✓' if correct else '✗'})"
    )


def log_evaluation_start(technique: str, total_samples: int) -> None:
    """Log the start of an evaluation run.

    Args:
        technique: Name of the prompting technique being evaluated
        total_samples: Total number of samples to evaluate
    """
    logger.info("=" * 80)
    logger.info(f"Starting evaluation: {technique}")
    logger.info(f"Total samples: {total_samples}")
    logger.info("=" * 80)


def log_evaluation_end(
    technique: str,
    accuracy: float,
    f1_macro: float,
    elapsed_seconds: float,
) -> None:
    """Log the completion of an evaluation run.

    Args:
        technique: Name of the prompting technique evaluated
        accuracy: Achieved accuracy
        f1_macro: Macro-averaged F1 score
        elapsed_seconds: Time taken for evaluation
    """
    logger.info("=" * 80)
    logger.success(f"Evaluation complete: {technique}")
    logger.success(f"Accuracy: {accuracy:.4f}")
    logger.success(f"F1-macro: {f1_macro:.4f}")
    logger.info(f"Time elapsed: {elapsed_seconds:.2f}s")
    logger.info("=" * 80)
