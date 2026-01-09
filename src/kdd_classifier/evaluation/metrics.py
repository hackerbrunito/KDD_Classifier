"""Evaluation metrics and result management.

This module provides functions for evaluating classifiers using scikit-learn
metrics and saving results in a structured format for report generation.
"""

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd
from loguru import logger
from sklearn.metrics import (
    accuracy_score,
    classification_report,
    confusion_matrix,
    precision_recall_fscore_support,
)

from kdd_classifier.classifiers.base import BaseClassifier
from kdd_classifier.config import settings
from kdd_classifier.data.loader import format_network_record, load_test_dataset
from kdd_classifier.utils.logging import log_evaluation_end, log_evaluation_start, log_prediction


def calculate_metrics(
    y_true: list[str],
    y_pred: list[str],
    labels: list[str] | None = None,
) -> dict[str, Any]:
    """Calculate comprehensive classification metrics.

    Computes accuracy, precision, recall, F1-score (both per-class and aggregated),
    and confusion matrix using scikit-learn.

    Args:
        y_true: True labels
        y_pred: Predicted labels
        labels: List of label names in order. If None, uses KDD categories.

    Returns:
        Dictionary containing:
        - accuracy: Overall accuracy
        - precision_macro: Macro-averaged precision
        - recall_macro: Macro-averaged recall
        - f1_macro: Macro-averaged F1-score
        - precision_weighted: Weighted-averaged precision
        - recall_weighted: Weighted-averaged recall
        - f1_weighted: Weighted-averaged F1-score
        - per_class: Dict with metrics for each class
        - confusion_matrix: 2D array of confusion matrix
        - classification_report: Detailed sklearn report dict

    Example:
        >>> metrics = calculate_metrics(y_true, y_pred)
        >>> print(f"Accuracy: {metrics['accuracy']:.2%}")
        >>> print(f"F1-macro: {metrics['f1_macro']:.2%}")
    """
    if labels is None:
        labels = ["normal", "dos", "probe", "r2l", "u2r"]

    # Overall accuracy
    accuracy = accuracy_score(y_true, y_pred)

    # Per-class metrics
    precision, recall, f1, support = precision_recall_fscore_support(
        y_true, y_pred, labels=labels, average=None, zero_division=0
    )

    # Macro-averaged metrics (equal weight for each class)
    precision_macro, recall_macro, f1_macro, _ = precision_recall_fscore_support(
        y_true, y_pred, average="macro", zero_division=0
    )

    # Weighted-averaged metrics (weighted by support)
    precision_weighted, recall_weighted, f1_weighted, _ = precision_recall_fscore_support(
        y_true, y_pred, average="weighted", zero_division=0
    )

    # Confusion matrix
    cm = confusion_matrix(y_true, y_pred, labels=labels)

    # Detailed classification report
    report = classification_report(y_true, y_pred, labels=labels, output_dict=True, zero_division=0)

    # Build per-class metrics dict
    per_class_metrics = {}
    for i, label in enumerate(labels):
        per_class_metrics[label] = {
            "precision": float(precision[i]),
            "recall": float(recall[i]),
            "f1": float(f1[i]),
            "support": int(support[i]),
        }

    metrics = {
        "accuracy": float(accuracy),
        "precision_macro": float(precision_macro),
        "recall_macro": float(recall_macro),
        "f1_macro": float(f1_macro),
        "precision_weighted": float(precision_weighted),
        "recall_weighted": float(recall_weighted),
        "f1_weighted": float(f1_weighted),
        "per_class": per_class_metrics,
        "confusion_matrix": cm.tolist(),
        "classification_report": report,
    }

    return metrics


def evaluate_classifier(
    classifier: BaseClassifier,
    technique_name: str,
    test_df: pd.DataFrame | None = None,
    save_to_file: bool = True,
    save_prompts: bool | None = None,
) -> dict[str, Any]:
    """Evaluate a classifier on the test dataset.

    Runs the classifier on all test samples, calculates metrics, and optionally
    saves results to a JSON file.

    Args:
        classifier: The classifier to evaluate (must implement BaseClassifier)
        technique_name: Name of the technique (e.g., "zero_shot", "few_shot")
        test_df: Test DataFrame. If None, loads from settings.test_dataset_path
        save_to_file: Whether to save results to results/{technique}_results.json
        save_prompts: Whether to save prompt examples for XAI traceability.
                     If None, uses settings.save_prompts

    Returns:
        Dictionary with complete evaluation results including:
        - technique: Name of the technique
        - timestamp: ISO timestamp of evaluation
        - dataset: Dataset information
        - metrics: All computed metrics
        - configuration: Model configuration used
        - predictions: List of individual predictions (sample_id, true, pred, correct)

    Example:
        >>> from kdd_classifier import ZeroShotClassifier
        >>> classifier = ZeroShotClassifier()
        >>> results = evaluate_classifier(classifier, "zero_shot")
        >>> print(f"Accuracy: {results['metrics']['accuracy']:.2%}")
    """
    if test_df is None:
        test_df = load_test_dataset()

    # Use settings default if not specified
    if save_prompts is None:
        save_prompts = settings.save_prompts

    log_evaluation_start(technique_name, len(test_df))

    # Get LM instance to access history for prompt examples
    import dspy
    lm = dspy.settings.lm

    # Clear previous history
    if lm and save_prompts:
        lm.history.clear()

    start_time = time.time()

    y_true = []
    y_pred = []
    predictions_log = []

    # Dictionary to store one prompt example per class (for XAI traceability)
    prompt_examples: dict[str, dict | None] = {
        "normal": None,
        "dos": None,
        "probe": None,
        "r2l": None,
        "u2r": None,
    }

    # Iterate over test samples
    for idx, row in test_df.iterrows():
        # Format record for LLM
        network_record = format_network_record(row)
        true_label = row["attack_category"]

        # Classify
        try:
            predicted_label, metadata = classifier.classify(network_record)
        except Exception as e:
            logger.error(f"Error classifying sample {idx}: {e}")
            predicted_label = "normal"  # Fallback
            metadata = {"error": str(e)}

        correct = predicted_label == true_label

        y_true.append(true_label)
        y_pred.append(predicted_label)

        # Capture prompt example for this class if we don't have one yet (XAI)
        if save_prompts and lm and prompt_examples[true_label] is None:
            if lm.history:  # Check if history is available
                # Copy the last history entry for this classification
                prompt_examples[true_label] = {
                    "sample_id": int(idx),
                    "true_label": true_label,
                    "predicted_label": predicted_label,
                    "correct": correct,
                    "history": lm.history[-1].copy(),  # Last LLM interaction
                }

        # Log prediction
        reasoning = metadata.get("reasoning", None)
        confidence = metadata.get("confidence", None)

        log_prediction(
            technique=technique_name,
            sample_id=int(idx),
            ground_truth=true_label,
            prediction=predicted_label,
            correct=correct,
            reasoning=reasoning,
            confidence=confidence,
        )

        # Store for results file
        predictions_log.append(
            {
                "sample_id": int(idx),
                "true_label": true_label,
                "predicted_label": predicted_label,
                "correct": correct,
            }
        )

        # Progress logging every 10%
        if (idx + 1) % max(1, len(test_df) // 10) == 0:
            logger.info(f"Progress: {idx + 1}/{len(test_df)} ({(idx+1)/len(test_df):.0%})")

    elapsed_time = time.time() - start_time

    # Calculate metrics
    metrics = calculate_metrics(y_true, y_pred)

    log_evaluation_end(
        technique=technique_name,
        accuracy=metrics["accuracy"],
        f1_macro=metrics["f1_macro"],
        elapsed_seconds=elapsed_time,
    )

    # Build results dictionary
    results = {
        "technique": technique_name,
        "timestamp": datetime.now().isoformat(),
        "dataset": {
            "total_samples": len(test_df),
            "samples_per_class": test_df["attack_category"].value_counts().to_dict(),
        },
        "metrics": metrics,
        "configuration": {
            "model": settings.model_name,
            "temperature": settings.temperature,
            "seed": settings.seed,
        },
        "elapsed_time_seconds": elapsed_time,
        "predictions": predictions_log,
    }

    # Add technique-specific configuration
    if hasattr(classifier, "n_samples"):
        results["configuration"]["n_samples"] = classifier.n_samples
    if hasattr(classifier, "temperature"):
        results["configuration"]["self_consistency_temperature"] = classifier.temperature

    # Save to file if requested
    if save_to_file:
        save_results(results, technique_name)

    # Save prompt examples for XAI traceability
    if save_prompts:
        save_prompt_examples(prompt_examples, technique_name)

    return results


def save_results(results: dict[str, Any], technique_name: str) -> Path:
    """Save evaluation results to a JSON file.

    Results are organized by model in subdirectories:
    - results/{model_slug}/{technique}_results.json

    Args:
        results: Results dictionary from evaluate_classifier
        technique_name: Name of the technique (used for filename)

    Returns:
        Path to the saved results file

    Example:
        >>> save_results(results, "zero_shot")
        PosixPath('results/claude_haiku_3/zero_shot_results.json')
    """
    settings.ensure_directories()

    # Create model-specific directory
    model_dir = settings.model_results_dir
    model_dir.mkdir(parents=True, exist_ok=True)

    results_path = model_dir / f"{technique_name}_results.json"

    with open(results_path, "w") as f:
        json.dump(results, f, indent=2)

    logger.success(f"Results saved to: {results_path}")
    logger.info(f"Model: {settings.get_model_slug()}")

    return results_path


def load_results(technique_name: str, model_slug: str | None = None) -> dict[str, Any] | None:
    """Load evaluation results from a JSON file.

    Args:
        technique_name: Name of the technique
        model_slug: Model identifier (e.g., "claude_haiku_3"). If None, uses current model.

    Returns:
        Results dictionary, or None if file doesn't exist

    Example:
        >>> results = load_results("zero_shot")  # Current model
        >>> results = load_results("zero_shot", "claude_haiku_3")  # Specific model
    """
    if model_slug is None:
        model_slug = settings.get_model_slug()

    results_path = settings.results_dir / model_slug / f"{technique_name}_results.json"

    if not results_path.exists():
        logger.warning(f"Results file not found: {results_path}")
        return None

    with open(results_path) as f:
        results = json.load(f)

    logger.info(f"Results loaded from: {results_path}")

    return results


def compare_techniques(technique_names: list[str]) -> pd.DataFrame:
    """Compare metrics across multiple techniques.

    Args:
        technique_names: List of technique names to compare

    Returns:
        DataFrame with comparison of metrics

    Example:
        >>> comparison = compare_techniques(["zero_shot", "few_shot", "cot"])
        >>> print(comparison)
    """
    comparison_data = []

    for technique in technique_names:
        results = load_results(technique)
        if results is None:
            logger.warning(f"Skipping {technique} (results not found)")
            continue

        metrics = results["metrics"]
        comparison_data.append(
            {
                "technique": technique,
                "accuracy": metrics["accuracy"],
                "precision_macro": metrics["precision_macro"],
                "recall_macro": metrics["recall_macro"],
                "f1_macro": metrics["f1_macro"],
                "timestamp": results["timestamp"],
            }
        )

    df = pd.DataFrame(comparison_data)

    if not df.empty:
        # Sort by f1_macro descending
        df = df.sort_values("f1_macro", ascending=False)

    return df


def save_prompt_examples(
    prompt_examples: dict[str, dict | None],
    technique_name: str,
) -> Path:
    """Save example prompts for explainability (XAI traceability).

    Saves one example prompt per class to demonstrate how the model
    processes different types of network traffic. This enables:
    - Understanding of model decision-making process
    - Audit trail for predictions
    - Documentation for academic/regulatory purposes

    Args:
        prompt_examples: Dictionary mapping class names to example data.
                        Each example contains sample_id, labels, and LLM history.
        technique_name: Name of the technique (e.g., "zero_shot", "cot")

    Returns:
        Path to the saved prompts file

    Example output structure:
        {
            "technique": "zero_shot",
            "timestamp": "2026-01-08T18:00:00",
            "model": "anthropic/claude-3-haiku-20240307",
            "num_examples": 5,
            "examples": [
                {
                    "class": "normal",
                    "sample_id": 5,
                    "true_label": "normal",
                    "predicted_label": "normal",
                    "correct": true,
                    "prompt": {
                        "messages": [{"role": "system", ...}, {"role": "user", ...}],
                        "outputs": ["[[ ## attack_type ## ]]\nnormal..."],
                        "response": "...",
                        "timestamp": "...",
                        "model": "..."
                    }
                },
                ...  # One example per class (5 total)
            ]
        }
    """
    settings.ensure_directories()

    # Create model-specific prompts subdirectory
    prompts_dir = settings.model_prompts_dir
    prompts_dir.mkdir(parents=True, exist_ok=True)

    # Build examples list (one per class)
    examples = []
    for class_name in ["normal", "dos", "probe", "r2l", "u2r"]:
        example = prompt_examples.get(class_name)
        if example:
            # Extract relevant fields from history
            history = example["history"]
            examples.append(
                {
                    "class": class_name,
                    "sample_id": example["sample_id"],
                    "true_label": example["true_label"],
                    "predicted_label": example["predicted_label"],
                    "correct": example["correct"],
                    "prompt": {
                        "messages": history.get("messages", []),
                        "outputs": history.get("outputs", []),
                        "response": str(history.get("response", "")),
                        "timestamp": history.get("timestamp", ""),
                        "model": history.get("model", ""),
                        "uuid": history.get("uuid", ""),
                    },
                }
            )

    # Build full structure
    prompts_data = {
        "technique": technique_name,
        "timestamp": datetime.now().isoformat(),
        "model": settings.model_name,
        "num_examples": len(examples),
        "examples": examples,
    }

    # Save to file
    prompts_path = prompts_dir / f"{technique_name}_prompts.json"
    with open(prompts_path, "w") as f:
        json.dump(prompts_data, f, indent=2, default=str)

    logger.success(f"Prompt examples saved to: {prompts_path}")
    logger.info(f"Captured {len(examples)}/5 class examples for XAI traceability")

    return prompts_path
