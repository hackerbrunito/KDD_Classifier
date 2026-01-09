#!/usr/bin/env python3
"""List available evaluation results organized by model."""

from pathlib import Path

from kdd_classifier.config import settings


def list_results():
    """List all available results organized by model."""
    results_dir = settings.results_dir

    if not results_dir.exists():
        print("No results directory found.")
        return

    print("\n" + "=" * 80)
    print("AVAILABLE EVALUATION RESULTS")
    print("=" * 80 + "\n")

    # Find all model directories
    model_dirs = [d for d in results_dir.iterdir() if d.is_dir() and not d.name.startswith(".")]

    if not model_dirs:
        print("No evaluation results found.")
        print(f"Run: uv run python -m kdd_classifier.cli evaluate <technique>")
        return

    for model_dir in sorted(model_dirs):
        print(f"📁 {model_dir.name}/")

        # Find all result files in this model directory
        result_files = sorted(model_dir.glob("*_results.json"))

        if not result_files:
            print("   (no results yet)")
        else:
            for result_file in result_files:
                technique = result_file.stem.replace("_results", "")
                print(f"   ├── {technique}_results.json")

        print()

    print("=" * 80)
    print(f"Total models: {len(model_dirs)}")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    list_results()
