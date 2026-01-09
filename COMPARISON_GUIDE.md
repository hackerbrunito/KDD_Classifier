# Comparison Guide

Quick reference for comparing evaluation results across techniques and models.

---

## 📊 Available Comparison Modes

### 1. Compare Techniques for ONE Model

Shows how different prompting techniques perform on the same model.

```bash
# Compare all 4 techniques for Ollama
uv run python scripts/compare_results.py --model ollama_llama3_1_8b

# Compare all 4 techniques for Claude Haiku
uv run python scripts/compare_results.py --model claude_haiku_3

# Compare all 4 techniques for Gemini (when available)
uv run python scripts/compare_results.py --model gemini_1_5_pro
```

**Output:**
| Technique         | Accuracy | Precision | Recall | F1-macro | Time    |
|-------------------|----------|-----------|--------|----------|---------|
| Zero-Shot         | 39.20%   | 40.44%    | 39.20% | 34.98%   | 2.89 min|
| Few-Shot          | 58.40%   | 57.42%    | 58.40% | 53.05%   | 6.89 min|
| CoT               | 35.60%   | 35.33%    | 35.60% | 27.77%   | 7.20 min|
| Self-Consistency  | 42.00%   | 57.33%    | 42.00% | 34.86%   | 6.90 min|

**Use case:** Find the best technique for a specific model.

---

### 2. Compare Models for ONE Technique

Shows how different models perform on the same prompting technique.

```bash
# Compare all models for Zero-Shot
uv run python scripts/compare_results.py --technique zero_shot

# Compare all models for Few-Shot
uv run python scripts/compare_results.py --technique few_shot

# Compare all models for Chain-of-Thought
uv run python scripts/compare_results.py --technique cot

# Compare all models for Self-Consistency
uv run python scripts/compare_results.py --technique self_consistency
```

**Output:**
| Model                | Full Model Name                     | Accuracy | F1-macro | Time     |
|----------------------|-------------------------------------|----------|----------|----------|
| claude_haiku_3       | anthropic/claude-3-haiku-20240307   | 58.40%   | 53.05%   | 6.89 min |
| ollama_llama3_1_8b   | ollama_chat/llama3.1:8b             | 39.20%   | 31.99%   | 11.21 min|

**Use case:** Find the best model for a specific technique.

---

### 3. Full Comparison Matrix (All Models × All Techniques)

Shows complete comparison across all models and techniques.

```bash
# Show everything
uv run python scripts/compare_results.py --all
```

**Output:**
| Model              | Technique         | Accuracy | F1-macro | Time       |
|--------------------|-------------------|----------|----------|------------|
| claude_haiku_3     | Zero-Shot         | 39.20%   | 34.98%   | 2.89 min   |
| claude_haiku_3     | Few-Shot          | 58.40%   | 53.05%   | 6.89 min   |
| claude_haiku_3     | CoT               | 35.60%   | 27.77%   | 7.20 min   |
| claude_haiku_3     | Self-Consistency  | 42.00%   | 34.86%   | 6.90 min   |
| ollama_llama3_1_8b | Zero-Shot         | 37.60%   | 30.07%   | 0.01 min   |
| ollama_llama3_1_8b | Few-Shot          | 39.20%   | 31.99%   | 11.21 min  |
| ollama_llama3_1_8b | CoT               | 39.20%   | 33.92%   | 131.79 min |
| ollama_llama3_1_8b | Self-Consistency  | 32.80%   | 30.41%   | 454.06 min |

**Use case:** Overview of all evaluations for report generation.

---

## 💾 Export Options

### Export to CSV (for Excel/spreadsheets)

```bash
# Export technique comparison to CSV
uv run python scripts/compare_results.py --model claude_haiku_3 --export csv
# → Saved: reports/claude_haiku_3_comparison.csv

# Export model comparison to CSV
uv run python scripts/compare_results.py --technique few_shot --export csv
# → Saved: reports/few_shot_models_comparison.csv

# Export full matrix to CSV
uv run python scripts/compare_results.py --all --export csv
# → Saved: reports/full_comparison.csv
```

**CSV format:**
```csv
technique,accuracy,precision_macro,recall_macro,f1_macro,time_seconds,time_minutes
Zero-Shot,0.392,0.4044,0.392,0.3498,173.19,2.89
Few-Shot,0.584,0.5742,0.584,0.5305,413.39,6.89
...
```

### Export to Markdown (for reports)

```bash
# Export technique comparison to Markdown
uv run python scripts/compare_results.py --model claude_haiku_3 --export markdown
# → Saved: reports/claude_haiku_3_comparison.md

# Export model comparison to Markdown
uv run python scripts/compare_results.py --technique few_shot --export markdown
# → Saved: reports/few_shot_models_comparison.md

# Export full matrix to Markdown
uv run python scripts/compare_results.py --all --export markdown
# → Saved: reports/full_comparison.md
```

**Markdown tables can be directly included in your final report!**

---

## 🔍 Utility Commands

### List Available Models

```bash
uv run python scripts/compare_results.py --list-models
```

**Output:**
```
📁 Available Models:

  • claude_haiku_3 (4 techniques)
  • ollama_llama3_1_8b (5 techniques)
  • gemini_1_5_pro (2 techniques)
```

### Show Help

```bash
uv run python scripts/compare_results.py --help
```

---

## 📈 Key Insights from Comparisons

### Best Technique per Model

Based on your current results:

**Claude Haiku 3.0:**
- ✅ **Best:** Few-Shot (58.40% accuracy, 53.05% F1)
- ⚠️ **Worst:** CoT (35.60% accuracy, 27.77% F1)
- ⏱️ **Fastest:** Zero-Shot (2.89 min)
- 💡 **Recommendation:** Use Few-Shot for best balance of speed + accuracy

**Ollama llama3.1:8b:**
- ✅ **Best:** CoT (39.20% accuracy, 33.92% F1)
- ⚠️ **Worst:** Self-Consistency (32.80% accuracy, 30.41% F1)
- ⏱️ **Fastest:** Zero-Shot (0.01 min / 0.8 seconds!)
- 💡 **Recommendation:** CoT if quality matters, Zero-Shot if speed is critical

### Best Model per Technique

**Few-Shot:**
- 🥇 Claude Haiku: **53.05% F1** (6.89 min)
- 🥈 Ollama: 31.99% F1 (11.21 min)
- 📊 **Winner:** Claude by +21.06 percentage points

**Zero-Shot:**
- 🥇 Claude Haiku: **34.98% F1** (2.89 min)
- 🥈 Ollama: 30.07% F1 (0.01 min)
- 📊 **Winner:** Claude by +4.91 pp, but Ollama is 289x faster!

**Chain-of-Thought:**
- 🥇 Ollama: **33.92% F1** (131.79 min)
- 🥈 Claude Haiku: 27.77% F1 (7.20 min)
- 📊 **Winner:** Ollama by +6.15 pp, but 18x slower

**Self-Consistency:**
- 🥇 Claude Haiku: **34.86% F1** (6.90 min)
- 🥈 Ollama: 30.41% F1 (454.06 min)
- 📊 **Winner:** Claude by +4.45 pp and 66x faster!

---

## 🎯 Recommendations for Your Report

### For Academic Report Tables

1. **Main comparison table** (use full matrix):
   ```bash
   uv run python scripts/compare_results.py --all --export markdown
   ```
   → Include in your report's "Results" section

2. **Best technique per model** (for analysis section):
   ```bash
   uv run python scripts/compare_results.py --model claude_haiku_3 --export markdown
   uv run python scripts/compare_results.py --model ollama_llama3_1_8b --export markdown
   ```

3. **Model comparison** (for discussion section):
   ```bash
   uv run python scripts/compare_results.py --technique few_shot --export markdown
   ```
   → Shows which model is best for your use case

### Quick Commands for Report Generation

```bash
# Generate all comparison tables for report
uv run python scripts/compare_results.py --all --export markdown
uv run python scripts/compare_results.py --model claude_haiku_3 --export csv
uv run python scripts/compare_results.py --technique few_shot --export csv

# Generate visualizations
uv run python scripts/generate_report.py claude_haiku_3
uv run python scripts/generate_report.py ollama_llama3_1_8b
```

---

## 📝 Example Workflow

### Scenario: Adding a new model (Gemini)

```bash
# 1. Configure Gemini in .env
# KDD_CLASSIFIER_MODEL_NAME=google/gemini-1.5-pro
# GOOGLE_API_KEY=your_key

# 2. Run evaluations
uv run python -m kdd_classifier.cli evaluate zero_shot
uv run python -m kdd_classifier.cli evaluate few_shot
uv run python -m kdd_classifier.cli evaluate cot
uv run python -m kdd_classifier.cli evaluate self_consistency

# 3. Compare Gemini's techniques
uv run python scripts/compare_results.py --model gemini_1_5_pro

# 4. Compare Gemini vs Claude vs Ollama
uv run python scripts/compare_results.py --technique few_shot
uv run python scripts/compare_results.py --all

# 5. Export for report
uv run python scripts/compare_results.py --all --export markdown
```

---

## 🔗 Related Scripts

- `scripts/list_results.py` - List all available results by model
- `scripts/generate_report.py` - Generate full report with visualizations
- `scripts/compare_results.py` - This comparison tool

---

**Generated:** 2026-01-09
**Project:** KDD Classifier - Network Intrusion Detection with Prompt Engineering
