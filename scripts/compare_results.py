#!/usr/bin/env python3
"""Compare evaluation results across techniques and/or models.

This script provides two comparison modes:
1. Single model: Compare 4 techniques for one model (table view)
2. Multi-model: Compare same technique across different models (table view)

Usage:
    # Compare techniques for one model
    python scripts/compare_results.py --model ollama_llama3_1_8b

    # Compare specific technique across all models
    python scripts/compare_results.py --technique zero_shot

    # Compare all techniques across all models (full matrix)
    python scripts/compare_results.py --all

    # Export to CSV
    python scripts/compare_results.py --model claude_haiku_3 --export csv
"""

import argparse
import json
from pathlib import Path
from typing import Literal

import pandas as pd
from rich.console import Console
from rich.table import Table

from kdd_classifier.config import settings


def load_result(model_slug: str, technique: str) -> dict | None:
    """Load a specific result file.

    Args:
        model_slug: Model identifier (e.g., "claude_haiku_3")
        technique: Technique name (e.g., "zero_shot")

    Returns:
        Results dictionary or None if file doesn't exist
    """
    result_path = settings.results_dir / model_slug / f"{technique}_results.json"
    if not result_path.exists():
        return None

    with open(result_path) as f:
        return json.load(f)


def get_available_models() -> list[str]:
    """Get list of model directories with results."""
    if not settings.results_dir.exists():
        return []

    return [
        d.name for d in settings.results_dir.iterdir()
        if d.is_dir() and not d.name.startswith(".")
    ]


def get_available_techniques(model_slug: str) -> list[str]:
    """Get list of available techniques for a model."""
    model_dir = settings.results_dir / model_slug
    if not model_dir.exists():
        return []

    return [
        f.stem.replace("_results", "")
        for f in model_dir.glob("*_results.json")
    ]


def compare_techniques_single_model(
    model_slug: str,
    metrics: list[str] | None = None,
) -> pd.DataFrame:
    """Compare all techniques for a single model.

    Args:
        model_slug: Model identifier
        metrics: List of metrics to include. If None, uses default set.

    Returns:
        DataFrame with technique comparison
    """
    if metrics is None:
        metrics = ["accuracy", "precision_macro", "recall_macro", "f1_macro"]

    techniques = ["zero_shot", "few_shot", "cot", "self_consistency"]
    data = []

    for tech in techniques:
        result = load_result(model_slug, tech)
        if result is None:
            continue

        row = {"technique": tech.replace("_", "-").title()}

        for metric in metrics:
            row[metric] = result["metrics"].get(metric, 0.0)

        # Add timing info
        row["time_seconds"] = result.get("elapsed_time_seconds", 0)
        row["time_minutes"] = row["time_seconds"] / 60

        data.append(row)

    return pd.DataFrame(data)


def compare_models_single_technique(
    technique: str,
    metrics: list[str] | None = None,
) -> pd.DataFrame:
    """Compare all models for a single technique.

    Args:
        technique: Technique name
        metrics: List of metrics to include. If None, uses default set.

    Returns:
        DataFrame with model comparison
    """
    if metrics is None:
        metrics = ["accuracy", "precision_macro", "recall_macro", "f1_macro"]

    models = get_available_models()
    data = []

    for model in models:
        result = load_result(model, technique)
        if result is None:
            continue

        row = {"model": model}

        # Add full model name from config
        row["full_model_name"] = result["configuration"].get("model", "unknown")

        for metric in metrics:
            row[metric] = result["metrics"].get(metric, 0.0)

        # Add timing info
        row["time_seconds"] = result.get("elapsed_time_seconds", 0)
        row["time_minutes"] = row["time_seconds"] / 60

        data.append(row)

    return pd.DataFrame(data)


def compare_all_models_all_techniques() -> pd.DataFrame:
    """Create full comparison matrix (models × techniques).

    Returns:
        DataFrame with multi-index (model, technique) showing F1-macro scores
    """
    models = get_available_models()
    techniques = ["zero_shot", "few_shot", "cot", "self_consistency"]

    data = []
    for model in models:
        for tech in techniques:
            result = load_result(model, tech)
            if result is None:
                continue

            data.append({
                "model": model,
                "technique": tech.replace("_", "-").title(),
                "accuracy": result["metrics"]["accuracy"],
                "f1_macro": result["metrics"]["f1_macro"],
                "precision_macro": result["metrics"]["precision_macro"],
                "recall_macro": result["metrics"]["recall_macro"],
                "time_minutes": result.get("elapsed_time_seconds", 0) / 60,
            })

    return pd.DataFrame(data)


def print_rich_table(
    df: pd.DataFrame,
    title: str,
    percentage_cols: list[str] | None = None,
) -> None:
    """Print a beautiful table using rich library.

    Args:
        df: DataFrame to display
        title: Table title
        percentage_cols: Columns to format as percentages
    """
    if percentage_cols is None:
        percentage_cols = ["accuracy", "precision_macro", "recall_macro", "f1_macro"]

    console = Console()
    table = Table(title=title, show_header=True, header_style="bold magenta")

    # Add columns
    for col in df.columns:
        table.add_column(col.replace("_", " ").title(), style="cyan")

    # Add rows
    for _, row in df.iterrows():
        formatted_row = []
        for col in df.columns:
            value = row[col]

            if col in percentage_cols:
                formatted_row.append(f"{value:.2%}")
            elif col == "time_minutes":
                formatted_row.append(f"{value:.2f} min")
            elif col == "time_seconds":
                formatted_row.append(f"{value:.1f} s")
            elif isinstance(value, float):
                formatted_row.append(f"{value:.4f}")
            else:
                formatted_row.append(str(value))

        table.add_row(*formatted_row)

    console.print(table)


def export_to_csv(df: pd.DataFrame, filename: str) -> None:
    """Export DataFrame to CSV file.

    Args:
        df: DataFrame to export
        filename: Output filename
    """
    output_path = Path("reports") / filename
    df.to_csv(output_path, index=False)
    print(f"\n✓ Exported to: {output_path}")


def export_to_markdown(df: pd.DataFrame, filename: str) -> None:
    """Export DataFrame to Markdown table.

    Args:
        df: DataFrame to export
        filename: Output filename
    """
    output_path = Path("reports") / filename

    # Format percentage columns
    df_formatted = df.copy()
    percentage_cols = ["accuracy", "precision_macro", "recall_macro", "f1_macro"]
    for col in percentage_cols:
        if col in df_formatted.columns:
            df_formatted[col] = df_formatted[col].apply(lambda x: f"{x:.2%}")

    if "time_minutes" in df_formatted.columns:
        df_formatted["time_minutes"] = df_formatted["time_minutes"].apply(lambda x: f"{x:.2f}")

    markdown = df_formatted.to_markdown(index=False)

    with open(output_path, "w") as f:
        f.write(f"# Comparison Results\n\n")
        f.write(markdown)

    print(f"\n✓ Exported to: {output_path}")


def main():
    """Main CLI function."""
    parser = argparse.ArgumentParser(
        description="Compare evaluation results across techniques and/or models",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Compare techniques for one model
  %(prog)s --model ollama_llama3_1_8b

  # Compare models for one technique
  %(prog)s --technique zero_shot

  # Full comparison matrix
  %(prog)s --all

  # Export to CSV
  %(prog)s --model claude_haiku_3 --export csv

  # Export to Markdown
  %(prog)s --technique cot --export markdown
        """
    )

    parser.add_argument(
        "--model",
        type=str,
        help="Compare techniques for this specific model (e.g., 'ollama_llama3_1_8b')"
    )

    parser.add_argument(
        "--technique",
        type=str,
        choices=["zero_shot", "few_shot", "cot", "self_consistency"],
        help="Compare models for this specific technique"
    )

    parser.add_argument(
        "--all",
        action="store_true",
        help="Show full comparison matrix (all models × all techniques)"
    )

    parser.add_argument(
        "--export",
        type=str,
        choices=["csv", "markdown"],
        help="Export results to CSV or Markdown file"
    )

    parser.add_argument(
        "--list-models",
        action="store_true",
        help="List available models with results"
    )

    args = parser.parse_args()

    # Handle --list-models
    if args.list_models:
        models = get_available_models()
        if not models:
            print("No models with results found.")
            return

        print("\n📁 Available Models:\n")
        for model in models:
            techniques = get_available_techniques(model)
            print(f"  • {model} ({len(techniques)} techniques)")
        print()
        return

    # Handle comparison modes
    if args.model:
        # Compare techniques for one model
        df = compare_techniques_single_model(args.model)

        if df.empty:
            print(f"❌ No results found for model: {args.model}")
            return

        title = f"Technique Comparison - {args.model}"
        print_rich_table(df, title)

        if args.export:
            filename = f"{args.model}_comparison.{args.export if args.export == 'csv' else 'md'}"
            if args.export == "csv":
                export_to_csv(df, filename)
            else:
                export_to_markdown(df, filename)

    elif args.technique:
        # Compare models for one technique
        df = compare_models_single_technique(args.technique)

        if df.empty:
            print(f"❌ No results found for technique: {args.technique}")
            return

        title = f"Model Comparison - {args.technique.replace('_', '-').title()}"
        print_rich_table(df, title)

        if args.export:
            filename = f"{args.technique}_models_comparison.{args.export if args.export == 'csv' else 'md'}"
            if args.export == "csv":
                export_to_csv(df, filename)
            else:
                export_to_markdown(df, filename)

    elif args.all:
        # Full comparison matrix
        df = compare_all_models_all_techniques()

        if df.empty:
            print("❌ No results found")
            return

        title = "Full Comparison: All Models × All Techniques"
        print_rich_table(df, title)

        if args.export:
            filename = f"full_comparison.{args.export if args.export == 'csv' else 'md'}"
            if args.export == "csv":
                export_to_csv(df, filename)
            else:
                export_to_markdown(df, filename)

    else:
        # No mode specified - show help
        parser.print_help()
        print("\n💡 Tip: Start with --list-models to see available data\n")


if __name__ == "__main__":
    main()
