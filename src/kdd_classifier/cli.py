"""Command-line interface for the KDD classifier.

This module provides a CLI for running evaluations, generating reports,
and interacting with the classifiers.
"""

import sys
from pathlib import Path

import dspy
from loguru import logger

from kdd_classifier.classifiers import (
    ChainOfThoughtClassifier,
    FewShotClassifier,
    SelfConsistencyClassifier,
    ZeroShotClassifier,
)
from kdd_classifier.classifiers.few_shot import create_demonstration_examples
from kdd_classifier.config import settings
from kdd_classifier.data.loader import load_test_dataset
from kdd_classifier.evaluation import evaluate_classifier
from kdd_classifier.utils.logging import setup_logging


def configure_dspy() -> None:
    """Configure DSPy with LLM settings (Ollama or Claude API)."""
    logger.info(f"Configuring DSPy with model: {settings.model_name}")

    # Determine if we're using a cloud API (Claude, OpenAI, etc.) or Ollama
    is_cloud_api = any(provider in settings.model_name for provider in ["anthropic/", "openai/", "google/", "cohere/"])

    if is_cloud_api:
        logger.info(f"Using cloud API: {settings.model_name.split('/')[0]}")
        # For cloud APIs, don't pass api_base (LiteLLM handles it)
        lm = dspy.LM(
            model=settings.model_name,
            temperature=settings.temperature,
            max_tokens=settings.max_tokens,
        )
    else:
        # For Ollama, pass api_base
        logger.info(f"Using Ollama at: {settings.api_base}")
        lm = dspy.LM(
            model=settings.model_name,
            api_base=settings.api_base,
            temperature=settings.temperature,
            max_tokens=settings.max_tokens,
        )

    dspy.configure(lm=lm)
    logger.success("DSPy configured successfully")


def evaluate_technique(technique: str) -> None:
    """Evaluate a specific prompting technique.

    Args:
        technique: One of "zero_shot", "few_shot", "cot", "self_consistency"
    """
    logger.info(f"Evaluating technique: {technique}")

    # Load test dataset
    test_df = load_test_dataset()

    # Instantiate classifier based on technique
    if technique == "zero_shot":
        classifier = ZeroShotClassifier()
    elif technique == "few_shot":
        classifier = FewShotClassifier()
        # Set demonstration examples
        demos = create_demonstration_examples(num_per_class=settings.few_shot_examples_per_class)
        classifier.set_demonstrations(demos)
        logger.info(f"Using {len(demos)} demonstration examples")
    elif technique == "cot" or technique == "chain_of_thought":
        classifier = ChainOfThoughtClassifier()
        technique = "cot"  # Normalize name
    elif technique == "self_consistency":
        classifier = SelfConsistencyClassifier(
            n_samples=settings.self_consistency_samples,
            temperature=settings.self_consistency_temperature,
        )
    else:
        logger.error(f"Unknown technique: {technique}")
        logger.info("Valid techniques: zero_shot, few_shot, cot, self_consistency")
        sys.exit(1)

    # Run evaluation
    results = evaluate_classifier(
        classifier=classifier,
        technique_name=technique,
        test_df=test_df,
        save_to_file=True,
    )

    # Print summary
    print("\n" + "=" * 80)
    print(f"EVALUATION RESULTS: {technique.upper()}")
    print("=" * 80)
    print(f"Accuracy:           {results['metrics']['accuracy']:.2%}")
    print(f"Precision (macro):  {results['metrics']['precision_macro']:.2%}")
    print(f"Recall (macro):     {results['metrics']['recall_macro']:.2%}")
    print(f"F1-score (macro):   {results['metrics']['f1_macro']:.2%}")
    print("=" * 80)
    print("\nPer-class metrics:")
    print("-" * 80)
    print(f"{'Class':<10} {'Precision':<12} {'Recall':<12} {'F1-score':<12} {'Support':<10}")
    print("-" * 80)

    for class_name, metrics in results["metrics"]["per_class"].items():
        print(
            f"{class_name:<10} "
            f"{metrics['precision']:<12.2%} "
            f"{metrics['recall']:<12.2%} "
            f"{metrics['f1']:<12.2%} "
            f"{metrics['support']:<10}"
        )

    print("=" * 80)
    print(f"\nResults saved to: results/{technique}_results.json")
    print(f"Time elapsed: {results['elapsed_time_seconds']:.2f} seconds")
    print("=" * 80 + "\n")


def main() -> None:
    """Main CLI entrypoint."""
    # Setup logging
    setup_logging()

    logger.info("=" * 80)
    logger.info("KDD CLASSIFIER - Prompt Engineering Practice")
    logger.info("Master's in AI Applied to Cybersecurity (UCAM)")
    logger.info("=" * 80)

    # Ensure directories exist
    settings.ensure_directories()

    # Configure DSPy
    try:
        configure_dspy()
    except Exception as e:
        logger.error(f"Failed to configure DSPy: {e}")
        logger.error("Make sure Ollama is running: ollama serve")
        sys.exit(1)

    # Parse command-line arguments
    if len(sys.argv) < 2:
        logger.error("Usage: python -m kdd_classifier.cli <command> [args]")
        logger.info("Commands:")
        logger.info("  evaluate <technique>  - Evaluate a prompting technique")
        logger.info("                          (zero_shot, few_shot, cot, self_consistency)")
        sys.exit(1)

    command = sys.argv[1]

    if command == "evaluate":
        if len(sys.argv) < 3:
            logger.error("Usage: python -m kdd_classifier.cli evaluate <technique>")
            sys.exit(1)

        technique = sys.argv[2]
        evaluate_technique(technique)

    else:
        logger.error(f"Unknown command: {command}")
        logger.info("Valid commands: evaluate")
        sys.exit(1)


if __name__ == "__main__":
    main()
