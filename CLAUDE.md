# KDD Classifier - Prompt Engineering Practice

## WHY

Educational project for Master's in AI Applied to Cybersecurity (UCAM - Módulo 8).

**Goal**: Build a network intrusion classifier using ONLY prompting techniques (no fine-tuning).
Learn how systematic prompt design and iteration influence prediction quality.

**Learning objectives**:
- Understand how each prompting technique impacts classification metrics
- Document the iterative improvement process with quantitative evidence
- Master DSPy framework for structured prompt engineering

## WHAT

**Stack**:
- Framework: DSPy 2.5+ (declarative Signatures, Modules, Optimizers)
- Model: Ollama llama3.1:8b (local inference)
- Dataset: KDD Cup 1999 (network intrusion detection)
- Tools: uv (package manager), ruff (linter/formatter), pytest, loguru

**Prompting techniques** (in order):
1. Zero-shot: Classification without examples
2. Few-shot: Classification with demonstrations
3. Chain-of-Thought (CoT): Step-by-step reasoning before classification
4. Self-Consistency: Multiple inferences + majority voting

**Key metrics**: accuracy, precision, recall, F1-score (macro and per class)

## HOW

### Essential Commands

```bash
# Setup
uv sync                              # Install all dependencies
uv run pre-commit install            # Configure git hooks

# Development
uv run ruff check . && uv run ruff format .    # Lint & format
uv run mypy src/                               # Type check
uv run pytest tests/ -v                        # Run tests

# Execution
uv run python -m kdd_classifier.cli evaluate --technique zero_shot
uv run python -m kdd_classifier.cli evaluate --technique few_shot
uv run python -m kdd_classifier.cli evaluate --technique cot
uv run python -m kdd_classifier.cli evaluate --technique self_consistency
```

### Workflow (Use Slash Commands)

1. `/setup` - Initialize project (download dataset, setup environment)
2. `/status` - Check current progress and next steps
3. `/evaluate <technique>` - Run evaluation for specific technique
4. `/report <technique|all>` - Generate report section(s)
5. `/demo` - Interactive classification demo

### Code Conventions

- **Type hints**: Required for all function signatures
- **Docstrings**: Google style for all public functions/classes
- **Reproducibility**: `SEED = 42` fixed across all randomness
- **Logging**: Use loguru for detailed tracing (enables report generation)
- **Modularity**: Each prompting technique = 1 independent file
- **Tests**: Minimum 80% coverage

### Project Structure

```
src/kdd_classifier/
├── config.py              # Settings with pydantic-settings
├── cli.py                 # Main CLI interface
├── data/loader.py         # KDD dataset download & preparation
├── classifiers/
│   ├── base.py            # Abstract base class
│   ├── signatures.py      # DSPy Signatures
│   ├── zero_shot.py
│   ├── few_shot.py
│   ├── chain_of_thought.py
│   └── self_consistency.py
├── evaluation/metrics.py  # Sklearn-based evaluation
└── utils/logging.py       # Loguru configuration
```

### Important Notes

- This is an EDUCATIONAL project: clarity > optimization
- Each technique builds on previous ones (iterative improvement)
- Results saved to `results/{technique}_results.json`
- Final deliverable: PDF report with prompts, metrics, comparisons
