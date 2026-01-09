# KDD Classifier - Network Intrusion Detection with Prompt Engineering

[![CI](https://github.com/usuario/kdd-classifier/workflows/CI/badge.svg)](https://github.com/usuario/kdd-classifier/actions)
[![Python 3.11+](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/downloads/)
[![Code style: ruff](https://img.shields.io/badge/code%20style-ruff-000000.svg)](https://github.com/astral-sh/ruff)
[![Type checked: mypy](https://img.shields.io/badge/type%20checked-mypy-blue.svg)](http://mypy-lang.org/)

Educational project for **Master's in AI Applied to Cybersecurity (UCAM) - Module 8: Prompt Engineering and MCPs**.

This project implements a network intrusion classifier using **ONLY prompting techniques** (no fine-tuning) with the [DSPy framework](https://dspy.ai) on the [KDD Cup 1999 dataset](https://kdd.ics.uci.edu/databases/kddcup99/kddcup99.html).

## 🎯 Objective

Build and compare 4 prompting techniques for network intrusion classification:

1. **Zero-shot**: Classification without examples, baseline approach
2. **Few-shot**: Classification with demonstration examples
3. **Chain-of-Thought (CoT)**: Step-by-step reasoning before classification
4. **Self-Consistency**: Multiple inferences + majority voting

Learn how systematic prompt design and iteration influence prediction quality through quantitative analysis.

## 🛠️ Tech Stack

| Component | Technology |
|-----------|-----------|
| Framework | DSPy 2.5+ |
| Model | Ollama llama3.1:8b (local) |
| Dataset | KDD Cup 1999 |
| Package Manager | uv |
| Linter/Formatter | ruff |
| Type Checker | mypy |
| Testing | pytest |
| Logging | loguru |
| CI/CD | GitHub Actions |

## 📋 Prerequisites

- **macOS** (or Linux)
- **Python 3.11+**
- **Ollama** installed and running
- **uv** package manager installed

### Install Ollama

```bash
# macOS
brew install ollama

# Or download from https://ollama.com
```

### Pull the Model

```bash
ollama pull llama3.1:8b
```

### Install uv

```bash
# macOS/Linux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

## 🚀 Quick Start

### 1. Clone the Repository

```bash
git clone https://github.com/usuario/kdd-classifier.git
cd kdd-classifier
```

### 2. Setup the Project

Run the Claude Code slash command or execute manually:

```bash
# Initialize project and install dependencies
uv sync

# Configure pre-commit hooks
uv run pre-commit install
```

### 3. Download and Prepare Dataset

The setup process will:
- Download KDD Cup 1999 dataset (10% subset)
- Create a balanced test set (100 samples per class = 500 total)
- Store in `data/` directory

```bash
# Via Claude Code
/setup

# Or via Python
uv run python -c "from kdd_classifier.data import prepare_balanced_test_set; prepare_balanced_test_set()"
```

### 4. Verify Ollama is Running

```bash
ollama list
ollama run llama3.1:8b "What is network intrusion detection?"
```

## 📖 Usage

### Via Claude Code (Recommended)

```bash
# Check project status
/status

# Evaluate a technique
/evaluate zero_shot
/evaluate few_shot
/evaluate cot
/evaluate self_consistency

# Generate report section
/report zero_shot
/report all

# Interactive demo
/demo
```

### Via Command Line

```bash
# Evaluate zero-shot technique
uv run python -m kdd_classifier.cli evaluate zero_shot

# Evaluate few-shot technique
uv run python -m kdd_classifier.cli evaluate few_shot

# Evaluate chain-of-thought technique
uv run python -m kdd_classifier.cli evaluate cot

# Evaluate self-consistency technique
uv run python -m kdd_classifier.cli evaluate self_consistency
```

### Via Python API

```python
import dspy
from kdd_classifier import ZeroShotClassifier
from kdd_classifier.config import settings
from kdd_classifier.data import load_test_dataset
from kdd_classifier.evaluation import evaluate_classifier

# Configure DSPy with Ollama
lm = dspy.LM(
    model=settings.model_name,
    api_base=settings.api_base,
    temperature=0.0,
)
dspy.configure(lm=lm)

# Load test data
test_df = load_test_dataset()

# Evaluate classifier
classifier = ZeroShotClassifier()
results = evaluate_classifier(classifier, "zero_shot", test_df)

print(f"Accuracy: {results['metrics']['accuracy']:.2%}")
print(f"F1-macro: {results['metrics']['f1_macro']:.2%}")
```

## 📁 Project Structure

```
kdd-classifier/
├── .claude/                    # Claude Code configuration
│   ├── commands/              # Custom slash commands
│   │   ├── setup.md
│   │   ├── status.md
│   │   ├── evaluate.md
│   │   ├── report.md
│   │   └── demo.md
│   └── settings.json          # Hooks and permissions
├── .github/
│   └── workflows/
│       └── ci.yml             # GitHub Actions CI/CD
├── src/kdd_classifier/
│   ├── config.py              # Configuration with pydantic-settings
│   ├── cli.py                 # CLI interface
│   ├── data/
│   │   └── loader.py          # KDD dataset download & preparation
│   ├── classifiers/
│   │   ├── base.py            # Abstract base class
│   │   ├── signatures.py      # DSPy Signatures
│   │   ├── zero_shot.py
│   │   ├── few_shot.py
│   │   ├── chain_of_thought.py
│   │   └── self_consistency.py
│   ├── evaluation/
│   │   └── metrics.py         # Evaluation with sklearn
│   └── utils/
│       └── logging.py         # Loguru configuration
├── tests/                     # Unit tests
│   ├── conftest.py
│   └── test_classifiers.py
├── data/                      # Datasets (gitignored)
├── results/                   # Evaluation results (gitignored)
├── reports/                   # Generated reports (gitignored)
├── CLAUDE.md                  # Project memory for Claude Code
├── PLAN.md                    # Execution plan
├── README.md
├── pyproject.toml             # Project configuration (PEP 621 + 735)
└── .pre-commit-config.yaml
```

## 🧪 Development

### Running Tests

```bash
# All tests
uv run pytest

# With coverage
uv run pytest --cov --cov-report=html

# Only unit tests (no integration)
uv run pytest -m unit

# Specific test file
uv run pytest tests/test_classifiers.py -v
```

### Code Quality

```bash
# Linting
uv run ruff check .

# Formatting
uv run ruff format .

# Type checking
uv run mypy src/

# All quality checks
uv run ruff check . && uv run ruff format --check . && uv run mypy src/
```

### Pre-commit Hooks

Hooks run automatically on `git commit`:

```bash
# Install hooks
uv run pre-commit install

# Run manually on all files
uv run pre-commit run --all-files
```

## 📊 Expected Results

Each evaluation generates:

- **JSON results file**: `results/{technique}_results.json`
  - Metrics (accuracy, precision, recall, F1)
  - Confusion matrix
  - Per-class performance
  - Individual predictions

- **Markdown report**: `reports/{technique}_section.md`
  - Technique description
  - Prompt/Signature used
  - Results analysis
  - Key improvements

### Metrics Format

```json
{
  "technique": "zero_shot",
  "timestamp": "2026-01-05T14:30:00",
  "metrics": {
    "accuracy": 0.75,
    "precision_macro": 0.72,
    "recall_macro": 0.70,
    "f1_macro": 0.71,
    "per_class": {
      "normal": {"precision": 0.85, "recall": 0.90, "f1": 0.87},
      "dos": {"precision": 0.80, "recall": 0.75, "f1": 0.77},
      ...
    }
  }
}
```

## 🎓 Learning Objectives

### Prompt Engineering Techniques

1. **Zero-shot**: Understand baseline performance with no examples
2. **Few-shot**: Learn how to select and use demonstration examples
3. **CoT**: Explore the impact of explicit reasoning on accuracy
4. **Self-Consistency**: Discover how voting improves robustness

### Technical Skills

- DSPy framework for structured prompting
- Systematic evaluation with scikit-learn metrics
- Python packaging with modern tools (uv, ruff, mypy)
- CI/CD with GitHub Actions
- Documentation and reproducibility

### Critical Analysis

- Compare techniques quantitatively (accuracy, F1, confusion matrices)
- Identify which techniques work best for which attack types
- Understand the accuracy vs. cost trade-off
- Document insights for academic report

## 📝 Deliverables

Final report (PDF) must include:

- [x] Dataset composition (500 samples, 100 per class)
- [x] For each technique:
  - Prompt with best results
  - Changes vs previous technique
  - Metrics achieved
  - Key elements that produced improvement
- [x] Confusion matrices (4 techniques)
- [x] Comparative visualizations
- [x] Table summarizing all metrics
- [x] Analysis and conclusions

Optional (bonus points):
- [ ] Prompt tuning with MIPROv2 optimizer
- [ ] Weights & Biases integration for tracking

## 🐛 Troubleshooting

### Ollama Connection Errors

```bash
# Check if Ollama is running
ollama list

# Start Ollama service
ollama serve

# Test connection
curl http://localhost:11434/api/tags
```

### Dataset Download Fails

```bash
# Manual download
cd data/
wget https://kdd.ics.uci.edu/databases/kddcup99/kddcup.data_10_percent.gz
```

### Import Errors

```bash
# Ensure you're using uv to run
uv run python -m kdd_classifier.cli evaluate zero_shot

# NOT: python -m kdd_classifier.cli evaluate zero_shot
```

## 📚 Resources

- [DSPy Documentation](https://dspy.ai)
- [KDD Cup 1999 Dataset](https://kdd.ics.uci.edu/databases/kddcup99/kddcup99.html)
- [Ollama Documentation](https://ollama.com/docs)
- [uv Documentation](https://docs.astral.sh/uv/)
- [Ruff Documentation](https://docs.astral.sh/ruff/)

## 📄 License

MIT License - Educational project for UCAM Master's program.

## 👤 Author

Estudiante UCAM - Master's in AI Applied to Cybersecurity

---

**Note**: This is an educational project. The focus is on learning prompt engineering techniques, not achieving state-of-the-art intrusion detection performance.
