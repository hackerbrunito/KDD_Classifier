#!/usr/bin/env python3
"""Generate comparative report for all prompting techniques.

This script creates a comprehensive Markdown report comparing all evaluated
techniques with metrics, visualizations, and LLM-generated insights.

The report uses a hybrid approach:
- Deterministic: All metrics, tables, calculations, and visualizations
- LLM-Generated: Narrative insights, analysis, and recommendations
"""

import argparse
import json
import sys
from pathlib import Path

import dspy
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from loguru import logger

from kdd_classifier.config import settings

# =============================================================================
# LLM PROMPT TEMPLATES
# =============================================================================

EXECUTIVE_SUMMARY_PROMPT = """You are a technical report writer for machine learning evaluation results.

Context:
- Task: Network Intrusion Detection (Binary classification: normal vs attacks)
- Dataset: KDD Cup 1999 ({num_samples} balanced samples: {samples_per_class} per class)
- Model: {model_name}
- Classes: normal, dos, probe, r2l, u2r
- Techniques Evaluated: {techniques_evaluated}

Results Summary (sorted by F1-macro):
{results_table}

Write a concise 150-200 word Executive Summary that:
1. States what was evaluated (prompting techniques for network intrusion detection)
2. Identifies the best performing technique with its F1-macro score
3. Mentions 1-2 key insights (e.g., speed vs accuracy trade-off, class detection patterns)
4. Uses objective, academic tone suitable for a technical report

Requirements:
- Do NOT include markdown headers or titles
- Start directly with the content
- Use past tense ("was evaluated", "achieved", "demonstrated")
- Be specific with numbers (percentages)
- Keep it factual, not promotional
"""

KEY_FINDINGS_PROMPT = """You are analyzing results for the {technique_name} prompting technique.

Technique Details:
{technique_description}

Performance Metrics:
- Accuracy: {accuracy:.2%}
- Precision (macro): {precision:.2%}
- Recall (macro): {recall:.2%}
- F1-macro: {f1_macro:.2%}
- Execution Time: {time_minutes:.2f} minutes

Per-Class F1-Scores:
{per_class_table}

Confusion Matrix Insights:
{confusion_insights}

Write 3-4 concise bullet points (max 120 words total) analyzing:
1. Overall performance quality (excellent/good/moderate/poor based on F1-macro)
2. Strongest performing class(es) (highest F1)
3. Weakest performing class(es) (lowest F1 or 0%)
4. One notable pattern (e.g., bias, misclassification tendency, speed trade-off)

Requirements:
- Use bullet points starting with "✅" for strengths, "❌" for weaknesses
- Be specific with class names and percentages
- Keep each bullet point to 1-2 sentences
- Focus on actionable observations
"""

OVERALL_ANALYSIS_PROMPT = """You are writing the Overall Analysis section comparing all techniques.

Complete Results:
{comparison_table}

Best Performers:
- Highest F1-macro: {best_f1_technique} ({best_f1_score:.2%})
- Highest Accuracy: {best_acc_technique} ({best_acc_score:.2%})
- Fastest: {fastest_technique} ({fastest_time:.2f} min)

Key Patterns Observed:
{patterns}

Write a 200-250 word analysis that:
1. Compares the 4 techniques objectively
2. Explains why certain techniques performed better
3. Identifies trade-offs (speed vs accuracy, complexity vs performance)
4. Notes any surprising or counterintuitive results
5. Discusses implications for the intrusion detection task

Requirements:
- Use 2-3 paragraphs
- Do NOT include section headers
- Reference specific techniques and metrics
- Maintain academic, analytical tone
- Provide insights, not just restating numbers
"""

CONCLUSIONS_PROMPT = """You are writing the Conclusions & Recommendations section.

Summary of Results:
{summary}

Context:
- This is for an academic project evaluating prompt engineering techniques
- The task is network intrusion detection (security-critical)
- Real-world deployment considerations: speed, accuracy, reliability

Write 150-200 words with:

**Best Technique for This Task:**
Which technique would you recommend and why? Consider F1-macro and the specific challenges of intrusion detection (class imbalance, false positives/negatives).

**Trade-offs:**
What are the key speed vs accuracy trade-offs observed?

**Recommendations for Production:**
Provide 2-3 specific recommendations:
- If speed is critical (real-time detection)
- If accuracy is critical (thorough analysis)
- If balanced performance is needed

Requirements:
- Use markdown subheadings (###) for the three sections
- Be prescriptive and actionable
- Reference specific techniques and metrics
- Consider the security context
"""

# =============================================================================
# LLM INSIGHT GENERATION
# =============================================================================


class InsightGenerator(dspy.Signature):
    """Generate narrative insights from structured evaluation data."""

    prompt = dspy.InputField(desc="Detailed prompt with data and instructions")
    insight = dspy.OutputField(desc="Generated narrative insight")


def generate_llm_insight(
    prompt: str,
    use_llm: bool = True,
    fallback_text: str = "[Analysis not available]",
) -> str:
    """Generate narrative insight using LLM.

    Args:
        prompt: Structured prompt with data and instructions
        use_llm: Whether to use LLM or return fallback
        fallback_text: Text to return if LLM disabled or fails

    Returns:
        Generated insight text
    """
    if not use_llm:
        return fallback_text

    try:
        generator = dspy.ChainOfThought(InsightGenerator)
        result = generator(prompt=prompt)
        return result.insight.strip()
    except Exception as e:
        logger.warning(f"LLM insight generation failed: {e}")
        return fallback_text


def get_technique_description(technique: str) -> str:
    """Get description of a prompting technique."""
    descriptions = {
        "zero_shot": "Baseline classification without demonstration examples. The model classifies based solely on the instruction and feature descriptions.",
        "few_shot": "Classification with 2 demonstration examples per class (10 total). The model learns patterns from examples before classifying.",
        "cot": "Chain-of-Thought prompting that requires step-by-step reasoning before classification. The model explicitly analyzes features before deciding.",
        "self_consistency": "Multiple inferences (5 samples) with majority voting. Uses temperature=0.7 for diversity, then aggregates predictions.",
    }
    return descriptions.get(technique, "Prompting technique for network intrusion classification.")


def analyze_confusion_matrix(cm: list[list[int]], labels: list[str]) -> str:
    """Analyze confusion matrix to extract insights.

    Args:
        cm: Confusion matrix
        labels: Class labels

    Returns:
        Text summary of confusion matrix patterns
    """
    insights = []

    for i, true_label in enumerate(labels):
        predicted_counts = cm[i]
        total = sum(predicted_counts)
        if total == 0:
            continue

        # Find most common misclassification
        predicted_idx = predicted_counts.index(max(predicted_counts))
        predicted_label = labels[predicted_idx]

        if predicted_idx == i:
            # Correct predictions
            accuracy = predicted_counts[i] / total * 100
            insights.append(f"- {true_label}: {accuracy:.0f}% correctly classified")
        else:
            # Misclassification
            misclass_rate = predicted_counts[predicted_idx] / total * 100
            insights.append(
                f"- {true_label}: {misclass_rate:.0f}% misclassified as {predicted_label}"
            )

    return "\n".join(insights[:3])  # Top 3 insights


def identify_patterns(df: pd.DataFrame) -> str:
    """Identify key patterns in comparison data.

    Args:
        df: DataFrame with technique comparison

    Returns:
        Text summary of patterns
    """
    patterns = []

    # Check if there's a clear winner
    f1_diff = df["F1-macro"].max() - df["F1-macro"].min()
    if f1_diff > 0.15:
        patterns.append(f"- Large performance variance ({f1_diff:.1%} F1 difference)")
    else:
        patterns.append("- Similar performance across techniques")

    # Check time variance
    time_diff = df["Time (min)"].max() / df["Time (min)"].min()
    if time_diff > 10:
        patterns.append(f"- Significant speed differences ({time_diff:.0f}x variance)")

    # Check if accuracy and F1 diverge
    acc_f1_corr = df["Accuracy"].corr(df["F1-macro"])
    if acc_f1_corr < 0.5:
        patterns.append("- Accuracy and F1-macro show different rankings")

    return "\n".join(patterns)


# =============================================================================
# DATA LOADING & PROCESSING
# =============================================================================


def load_results(technique: str, model_slug: str | None = None) -> dict | None:
    """Load results for a specific technique and model.

    Args:
        technique: Technique name (e.g., "zero_shot")
        model_slug: Model identifier. If None, uses current model.
    """
    if model_slug:
        results_path = settings.results_dir / model_slug / f"{technique}_results.json"
    else:
        model_slug = settings.get_model_slug()
        results_path = settings.results_dir / model_slug / f"{technique}_results.json"

    if not results_path.exists():
        logger.warning(f"{technique} results not found for model {model_slug}")
        return None

    with open(results_path) as f:
        return json.load(f)


def create_comparison_table(model_slug: str | None = None) -> pd.DataFrame:
    """Create comparison table of all techniques."""
    techniques = ["zero_shot", "few_shot", "cot", "self_consistency"]
    data = []

    for tech in techniques:
        results = load_results(tech, model_slug=model_slug)
        if results is None:
            continue

        metrics = results["metrics"]
        data.append(
            {
                "Technique": tech.replace("_", "-").title(),
                "Accuracy": metrics["accuracy"],
                "Precision": metrics["precision_macro"],
                "Recall": metrics["recall_macro"],
                "F1-macro": metrics["f1_macro"],
                "Time (min)": results["elapsed_time_seconds"] / 60,
            }
        )

    return pd.DataFrame(data)


# =============================================================================
# VISUALIZATIONS
# =============================================================================


def plot_metrics_comparison(df: pd.DataFrame, model_slug: str | None = None):
    """Create bar plot comparing metrics across techniques."""
    fig, axes = plt.subplots(2, 2, figsize=(14, 10))
    model_name = f" - {model_slug}" if model_slug else ""
    fig.suptitle(f"Metrics Comparison Across Techniques{model_name}", fontsize=16, fontweight="bold")

    metrics = ["Accuracy", "Precision", "Recall", "F1-macro"]
    colors = ["#3498db", "#e74c3c", "#2ecc71", "#f39c12"]

    for idx, (ax, metric) in enumerate(zip(axes.flat, metrics)):
        bars = ax.bar(df["Technique"], df[metric], color=colors[idx], alpha=0.7)
        ax.set_ylabel(metric, fontsize=12)
        ax.set_ylim(0, 1)
        ax.set_title(f"{metric} by Technique", fontsize=13, fontweight="bold")
        ax.grid(axis="y", alpha=0.3)

        # Add value labels on bars
        for bar in bars:
            height = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2.0,
                height,
                f"{height:.2%}",
                ha="center",
                va="bottom",
                fontsize=10,
            )

    plt.tight_layout()
    plt.savefig("reports/metrics_comparison.png", dpi=300, bbox_inches="tight")
    logger.info("✓ Saved: reports/metrics_comparison.png")


def plot_confusion_matrices(model_slug: str | None = None):
    """Create confusion matrix heatmaps for all techniques."""
    techniques = ["zero_shot", "few_shot", "cot", "self_consistency"]
    labels = ["normal", "dos", "probe", "r2l", "u2r"]

    fig, axes = plt.subplots(2, 2, figsize=(14, 12))
    model_name = f" - {model_slug}" if model_slug else ""
    fig.suptitle(f"Confusion Matrices by Technique{model_name}", fontsize=16, fontweight="bold")

    for idx, tech in enumerate(techniques):
        results = load_results(tech, model_slug=model_slug)
        if results is None:
            continue

        cm = results["metrics"]["confusion_matrix"]
        ax = axes.flat[idx]

        sns.heatmap(
            cm,
            annot=True,
            fmt="d",
            cmap="Blues",
            xticklabels=labels,
            yticklabels=labels,
            ax=ax,
            cbar_kws={"label": "Count"},
        )

        ax.set_title(tech.replace("_", "-").title(), fontsize=13, fontweight="bold")
        ax.set_ylabel("True Label", fontsize=11)
        ax.set_xlabel("Predicted Label", fontsize=11)

    plt.tight_layout()
    plt.savefig("reports/confusion_matrices.png", dpi=300, bbox_inches="tight")
    logger.info("✓ Saved: reports/confusion_matrices.png")


def plot_per_class_f1(model_slug: str | None = None):
    """Plot F1-score per class for all techniques."""
    techniques = ["zero_shot", "few_shot", "cot", "self_consistency"]
    classes = ["normal", "dos", "probe", "r2l", "u2r"]

    data = []
    for tech in techniques:
        results = load_results(tech, model_slug=model_slug)
        if results is None:
            continue

        for cls in classes:
            f1 = results["metrics"]["per_class"][cls]["f1"]
            data.append({"Technique": tech.replace("_", "-").title(), "Class": cls, "F1": f1})

    df = pd.DataFrame(data)

    plt.figure(figsize=(12, 6))
    sns.barplot(data=df, x="Class", y="F1", hue="Technique", palette="Set2")
    plt.title("F1-Score by Class and Technique", fontsize=14, fontweight="bold")
    plt.ylabel("F1-Score", fontsize=12)
    plt.xlabel("Attack Class", fontsize=12)
    plt.ylim(0, 1)
    plt.legend(title="Technique", loc="upper right")
    plt.grid(axis="y", alpha=0.3)

    plt.tight_layout()
    plt.savefig("reports/per_class_f1.png", dpi=300, bbox_inches="tight")
    logger.info("✓ Saved: reports/per_class_f1.png")


# =============================================================================
# REPORT GENERATION
# =============================================================================


def generate_markdown_report(model_slug: str | None = None, use_llm: bool = True):
    """Generate comprehensive Markdown report with LLM insights.

    Args:
        model_slug: Model identifier. If None, uses current model.
        use_llm: Whether to use LLM for narrative generation
    """
    if model_slug is None:
        model_slug = settings.get_model_slug()

    df = create_comparison_table(model_slug=model_slug)

    if df.empty:
        logger.error(f"No results found for model: {model_slug}")
        return

    # Load first result to get dataset info
    first_result = load_results(df["Technique"].iloc[0].lower().replace("-", "_"), model_slug)
    dataset_info = first_result.get("dataset", {})
    model_name = first_result["configuration"]["model"]

    # ==========================================================================
    # GENERATE LLM INSIGHTS
    # ==========================================================================

    logger.info("Generating Executive Summary..." if use_llm else "Using template for Executive Summary...")

    # Executive Summary
    exec_summary_data = {
        "num_samples": dataset_info.get("total_samples", 250),
        "samples_per_class": 50,
        "model_name": model_name,
        "techniques_evaluated": ", ".join(df["Technique"].tolist()),
        "results_table": df.to_string(index=False),
    }
    executive_summary = generate_llm_insight(
        EXECUTIVE_SUMMARY_PROMPT.format(**exec_summary_data),
        use_llm=use_llm,
        fallback_text="This report presents a comparative analysis of four prompting techniques for network intrusion detection using the KDD Cup 1999 dataset. The techniques evaluated include Zero-Shot, Few-Shot, Chain-of-Thought, and Self-Consistency approaches.",
    )

    # Overall Analysis
    logger.info("Generating Overall Analysis..." if use_llm else "Using template for Overall Analysis...")

    best_f1_idx = df["F1-macro"].idxmax()
    best_acc_idx = df["Accuracy"].idxmax()
    fastest_idx = df["Time (min)"].idxmin()

    analysis_data = {
        "comparison_table": df.to_string(index=False),
        "best_f1_technique": df.loc[best_f1_idx, "Technique"],
        "best_f1_score": df.loc[best_f1_idx, "F1-macro"],
        "best_acc_technique": df.loc[best_acc_idx, "Technique"],
        "best_acc_score": df.loc[best_acc_idx, "Accuracy"],
        "fastest_technique": df.loc[fastest_idx, "Technique"],
        "fastest_time": df.loc[fastest_idx, "Time (min)"],
        "patterns": identify_patterns(df),
    }
    overall_analysis = generate_llm_insight(
        OVERALL_ANALYSIS_PROMPT.format(**analysis_data),
        use_llm=use_llm,
        fallback_text="The evaluation reveals varying performance across the four prompting techniques, with trade-offs between accuracy and execution time.",
    )

    # Conclusions
    logger.info("Generating Conclusions..." if use_llm else "Using template for Conclusions...")

    conclusions_data = {
        "summary": df.to_string(index=False),
    }
    conclusions = generate_llm_insight(
        CONCLUSIONS_PROMPT.format(**conclusions_data),
        use_llm=use_llm,
        fallback_text="### Best Technique for This Task\nBased on the evaluation results, consider the specific requirements of your deployment scenario.\n\n### Trade-offs\nSpeed and accuracy present clear trade-offs across techniques.\n\n### Recommendations for Production\nChoose techniques based on your priority: real-time detection vs. thorough analysis.",
    )

    # ==========================================================================
    # BUILD REPORT STRUCTURE
    # ==========================================================================

    report = f"""# KDD Classifier - Comparative Report

**Generated:** {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}
**Model:** {model_slug} (`{model_name}`)
**Project:** Network Intrusion Detection with Prompt Engineering
**Dataset:** KDD Cup 1999 ({dataset_info.get('total_samples', 250)} balanced samples)

---

## Executive Summary

{executive_summary}

---

## Overall Results

### Metrics Comparison

{df.to_markdown(index=False, floatfmt=".4f")}

### Best Performing Technique

- **Highest Accuracy**: {df.loc[df['Accuracy'].idxmax(), 'Technique']} ({df['Accuracy'].max():.2%})
- **Highest F1-macro**: {df.loc[df['F1-macro'].idxmax(), 'Technique']} ({df['F1-macro'].max():.2%})
- **Fastest**: {df.loc[df['Time (min)'].idxmin(), 'Technique']} ({df['Time (min)'].min():.2f} min)

### Improvement Over Baseline

"""

    # Calculate improvements
    baseline = df[df["Technique"] == "Zero-Shot"].iloc[0]
    for _, row in df.iterrows():
        if row["Technique"] != "Zero-Shot":
            acc_improvement = (row["Accuracy"] - baseline["Accuracy"]) * 100
            f1_improvement = (row["F1-macro"] - baseline["F1-macro"]) * 100
            report += f"""
**{row['Technique']}**:
- Accuracy: {acc_improvement:+.2f} percentage points
- F1-macro: {f1_improvement:+.2f} percentage points
"""

    report += """

---

## Visualizations

### Metrics Comparison

![Metrics Comparison](metrics_comparison.png)

### Confusion Matrices

![Confusion Matrices](confusion_matrices.png)

### Per-Class F1-Scores

![Per-Class F1](per_class_f1.png)

---

## Per-Technique Analysis

"""

    # Generate insights for each technique
    techniques = ["zero_shot", "few_shot", "cot", "self_consistency"]
    for tech in techniques:
        results = load_results(tech, model_slug=model_slug)
        if results is None:
            continue

        logger.info(f"Generating insights for {tech}..." if use_llm else f"Using template for {tech}...")

        metrics = results["metrics"]

        # Build per-class table
        per_class_lines = []
        for cls in ["normal", "dos", "probe", "r2l", "u2r"]:
            cls_metrics = metrics["per_class"][cls]
            per_class_lines.append(
                f"  {cls}: F1={cls_metrics['f1']:.2%}, Precision={cls_metrics['precision']:.2%}, Recall={cls_metrics['recall']:.2%}"
            )
        per_class_table = "\n".join(per_class_lines)

        # Generate technique-specific insights
        findings_data = {
            "technique_name": tech.replace("_", "-").title(),
            "technique_description": get_technique_description(tech),
            "accuracy": metrics["accuracy"],
            "precision": metrics["precision_macro"],
            "recall": metrics["recall_macro"],
            "f1_macro": metrics["f1_macro"],
            "time_minutes": results["elapsed_time_seconds"] / 60,
            "per_class_table": per_class_table,
            "confusion_insights": analyze_confusion_matrix(
                metrics["confusion_matrix"], ["normal", "dos", "probe", "r2l", "u2r"]
            ),
        }

        technique_insights = generate_llm_insight(
            KEY_FINDINGS_PROMPT.format(**findings_data),
            use_llm=use_llm,
            fallback_text=f"Analysis of {tech.replace('_', '-').title()} performance.",
        )

        report += f"""
### {tech.replace('_', '-').title()}

| Class  | Precision | Recall | F1-Score | Support |
|--------|-----------|--------|----------|---------|
"""
        for cls in ["normal", "dos", "probe", "r2l", "u2r"]:
            cls_metrics = metrics["per_class"][cls]
            report += f"| {cls:<6} | {cls_metrics['precision']:.2%} | {cls_metrics['recall']:.2%} | {cls_metrics['f1']:.2%} | {cls_metrics['support']} |\n"

        report += f"""
**Key Findings:**

{technique_insights}

"""

    report += f"""
---

## Overall Analysis

{overall_analysis}

---

## Conclusions & Recommendations

{conclusions}

---

## Appendix

### Configuration

- **Model**: {model_name}
- **Temperature**: {first_result['configuration']['temperature']}
- **Seed**: {first_result['configuration']['seed']}
- **Dataset**: KDD Cup 1999 ({dataset_info.get('total_samples', 250)} balanced samples)
- **Samples per class**: {dataset_info.get('samples_per_class', {}).get('normal', 50)}

### Reproducibility

All results are reproducible with:

```bash
# Set model in .env
KDD_CLASSIFIER_MODEL_NAME={model_name}

# Run evaluations
uv run python -m kdd_classifier.cli evaluate <technique>
```

### Report Generation

This report was generated {'with LLM-powered insights' if use_llm else 'using template text'}:

```bash
uv run python scripts/generate_report.py {model_slug}{'--use-llm' if use_llm else ' --no-llm'}
```

---

**End of Report**
"""

    # Save report
    output_path = Path("reports") / f"COMPARATIVE_REPORT_{model_slug}.md"
    with open(output_path, "w") as f:
        f.write(report)

    logger.success(f"✓ Saved: {output_path}")


# =============================================================================
# MAIN
# =============================================================================


def main():
    """Generate all visualizations and report."""
    parser = argparse.ArgumentParser(
        description="Generate comparative evaluation report with visualizations",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  # Auto-detect model and use LLM insights
  %(prog)s

  # Generate for specific model with LLM insights
  %(prog)s claude_haiku_3

  # Generate without LLM (template mode)
  %(prog)s ollama_llama3_1_8b --no-llm

  # Force LLM usage
  %(prog)s --use-llm
        """,
    )

    parser.add_argument(
        "model_slug",
        nargs="?",
        help="Model identifier (e.g., 'claude_haiku_3'). Auto-detects if not specified.",
    )

    parser.add_argument(
        "--use-llm",
        action="store_true",
        default=None,
        help="Generate narrative insights using LLM (default if LLM configured)",
    )

    parser.add_argument(
        "--no-llm",
        action="store_true",
        help="Use template text instead of LLM-generated insights",
    )

    args = parser.parse_args()

    # Determine model_slug
    model_slug = args.model_slug
    if not model_slug:
        # Auto-detect: find first model directory with results
        results_dir = settings.results_dir
        if results_dir.exists():
            model_dirs = [d for d in results_dir.iterdir() if d.is_dir() and not d.name.startswith(".")]
            if model_dirs:
                model_slug = model_dirs[0].name
                logger.info(f"Auto-detected model: {model_slug}")
            else:
                logger.error("No model results found. Run evaluations first.")
                sys.exit(1)
        else:
            logger.error("Results directory not found. Run evaluations first.")
            sys.exit(1)

    # Determine LLM usage
    use_llm = True  # Default
    if args.no_llm:
        use_llm = False
    elif args.use_llm is not None:
        use_llm = args.use_llm

    # Initialize DSPy if using LLM
    if use_llm:
        try:
            import dspy
            # Configure DSPy with the model from settings
            # Use higher max_tokens for report generation (longer insights)
            lm = dspy.LM(
                model=settings.model_name,
                api_base=settings.api_base if "ollama" in settings.model_name.lower() else None,
                temperature=settings.temperature,
                max_tokens=800,  # Higher for narrative generation
            )
            dspy.configure(lm=lm)
            logger.info(f"Using LLM for insights: {settings.model_name}")
        except Exception as e:
            logger.warning(f"LLM initialization issue: {e}. Falling back to templates.")
            use_llm = False

    print("\n" + "=" * 80)
    print("GENERATING COMPARATIVE REPORT")
    print(f"Model: {model_slug}")
    print(f"Mode: {'LLM-Generated Insights' if use_llm else 'Template Mode'}")
    print("=" * 80 + "\n")

    # Ensure reports directory exists
    Path("reports").mkdir(exist_ok=True)

    # Generate visualizations
    logger.info("Creating visualizations...")
    df = create_comparison_table(model_slug=model_slug)

    if df.empty:
        logger.error(f"No results found for model: {model_slug}")
        print("\nUsage: python scripts/generate_report.py [model_slug]")
        print("Example: python scripts/generate_report.py ollama_llama3_1_8b")
        sys.exit(1)

    logger.info(f"Loaded {len(df)} technique results\n")

    plot_metrics_comparison(df, model_slug=model_slug)
    plot_confusion_matrices(model_slug=model_slug)
    plot_per_class_f1(model_slug=model_slug)

    # Generate Markdown report
    logger.info("\nGenerating Markdown report...\n")
    generate_markdown_report(model_slug=model_slug, use_llm=use_llm)

    print("\n" + "=" * 80)
    print("✅ REPORT GENERATION COMPLETE")
    print("=" * 80)
    print("\nGenerated files:")
    print(f"  - reports/COMPARATIVE_REPORT_{model_slug}.md")
    print("  - reports/metrics_comparison.png")
    print("  - reports/confusion_matrices.png")
    print("  - reports/per_class_f1.png")
    print(f"\nNext step: Review reports/COMPARATIVE_REPORT_{model_slug}.md")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
