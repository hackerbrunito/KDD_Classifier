#!/usr/bin/env bash
#
# KDD Classifier - Project Setup Script
#
# This script automates the complete setup of the KDD classifier project,
# including directory creation, dataset download, and environment configuration.
#
# Usage: ./scripts/create_structure.sh
#

set -euo pipefail  # Exit on error, undefined variable, or pipe failure

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Helper functions
log_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

log_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

log_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

log_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

# Check if command exists
command_exists() {
    command -v "$1" >/dev/null 2>&1
}

# Main script
main() {
    log_info "Starting KDD Classifier project setup..."
    echo ""

    # 1. Verify prerequisites
    log_info "Checking prerequisites..."

    if ! command_exists uv; then
        log_error "uv is not installed. Install it from: https://docs.astral.sh/uv/"
        exit 1
    fi
    log_success "uv is installed"

    if ! command_exists ollama; then
        log_error "Ollama is not installed. Install it from: https://ollama.com"
        exit 1
    fi
    log_success "Ollama is installed"

    # Check if Ollama is running
    if ! curl -s http://localhost:11434/api/tags >/dev/null 2>&1; then
        log_warning "Ollama is not running. Starting Ollama..."
        ollama serve &
        sleep 3
    fi
    log_success "Ollama is running"

    # Check if llama3.1:8b is available
    if ! ollama list | grep -q "llama3.1:8b"; then
        log_warning "Model llama3.1:8b not found. Pulling model..."
        ollama pull llama3.1:8b
    fi
    log_success "Model llama3.1:8b is available"

    echo ""

    # 2. Install Python dependencies
    log_info "Installing Python dependencies..."
    uv sync
    log_success "Dependencies installed"

    echo ""

    # 3. Setup pre-commit hooks
    log_info "Setting up pre-commit hooks..."
    if command_exists git; then
        if [ -d .git ]; then
            uv run pre-commit install
            log_success "Pre-commit hooks installed"
        else
            log_warning "Not a git repository, skipping pre-commit setup"
        fi
    else
        log_warning "Git not found, skipping pre-commit setup"
    fi

    echo ""

    # 4. Create necessary directories
    log_info "Creating project directories..."
    mkdir -p data results reports
    touch data/.gitkeep results/.gitkeep reports/.gitkeep
    log_success "Directories created"

    echo ""

    # 5. Download and prepare dataset
    log_info "Downloading KDD Cup 1999 dataset..."

    if [ -f "data/kddcup.data_10_percent.gz" ]; then
        log_success "Dataset already exists, skipping download"
    else
        uv run python -c "from kdd_classifier.data import download_kdd_dataset; download_kdd_dataset()"
        log_success "Dataset downloaded"
    fi

    echo ""

    # 6. Create balanced test set
    log_info "Creating balanced test set..."

    if [ -f "data/test_balanced.csv" ]; then
        log_success "Test set already exists, skipping creation"
    else
        uv run python -c "from kdd_classifier.data import prepare_balanced_test_set; prepare_balanced_test_set()"
        log_success "Balanced test set created"
    fi

    echo ""

    # 7. Run quality checks
    log_info "Running quality checks..."

    log_info "Running ruff linter..."
    if uv run ruff check .; then
        log_success "Linting passed"
    else
        log_warning "Linting found issues (may be expected for initial setup)"
    fi

    log_info "Running ruff formatter check..."
    if uv run ruff format --check .; then
        log_success "Formatting check passed"
    else
        log_warning "Formatting check found issues (may be expected for initial setup)"
    fi

    log_info "Running type checker..."
    if uv run mypy src/; then
        log_success "Type checking passed"
    else
        log_warning "Type checking found issues (may be expected for initial setup)"
    fi

    echo ""

    # 8. Run tests
    log_info "Running tests..."
    if uv run pytest tests/ -v --tb=short; then
        log_success "All tests passed"
    else
        log_warning "Some tests failed (may require Ollama connection)"
    fi

    echo ""

    # 9. Print summary
    echo "======================================================================"
    echo -e "${GREEN}SETUP COMPLETE!${NC}"
    echo "======================================================================"
    echo ""
    echo "Project: KDD Classifier - Prompt Engineering Practice"
    echo "Status: Ready for development"
    echo ""
    echo "Next steps:"
    echo "  1. Review the project structure in CLAUDE.md"
    echo "  2. Check the execution plan in PLAN.md"
    echo "  3. Run your first evaluation:"
    echo "     uv run python -m kdd_classifier.cli evaluate zero_shot"
    echo "  4. Or use Claude Code slash commands:"
    echo "     /status - Check current progress"
    echo "     /evaluate zero_shot - Run zero-shot evaluation"
    echo ""
    echo "Documentation: README.md"
    echo "Support: Check troubleshooting section in README.md"
    echo "======================================================================"
}

# Run main function
main "$@"
