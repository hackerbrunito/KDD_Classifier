"""Unit tests for all classifier implementations.

These tests verify that classifiers are properly initialized,
can make predictions, and return expected output formats.
"""

import pytest

import dspy
from kdd_classifier.classifiers import (
    ChainOfThoughtClassifier,
    FewShotClassifier,
    SelfConsistencyClassifier,
    ZeroShotClassifier,
)
from kdd_classifier.classifiers.few_shot import create_demonstration_examples


class TestZeroShotClassifier:
    """Tests for ZeroShotClassifier."""

    def test_initialization(self):
        """Test that ZeroShotClassifier initializes correctly."""
        classifier = ZeroShotClassifier()
        assert classifier.name == "ZeroShotClassifier"
        assert hasattr(classifier, "predictor")

    def test_classify_returns_valid_tuple(self, sample_network_record):
        """Test that classify returns (attack_type, metadata) tuple."""
        classifier = ZeroShotClassifier()

        # Note: This test requires Ollama to be running
        # In a real test suite, you'd mock the LM response
        # For now, we'll just test the structure
        result = classifier.classify(sample_network_record)

        assert isinstance(result, tuple)
        assert len(result) == 2

        attack_type, metadata = result
        assert attack_type in ["normal", "dos", "probe", "r2l", "u2r"]
        assert isinstance(metadata, dict)
        assert "technique" in metadata
        assert metadata["technique"] == "zero_shot"

    def test_repr(self):
        """Test string representation."""
        classifier = ZeroShotClassifier()
        assert repr(classifier) == "ZeroShotClassifier()"


class TestFewShotClassifier:
    """Tests for FewShotClassifier."""

    def test_initialization_without_demos(self):
        """Test initialization without demonstration examples."""
        classifier = FewShotClassifier()
        assert classifier.name == "FewShotClassifier"
        assert len(classifier.predictor.demos) == 0

    def test_initialization_with_demos(self):
        """Test initialization with demonstration examples."""
        demos = create_demonstration_examples(num_per_class=1)
        classifier = FewShotClassifier(demonstrations=demos)
        assert len(classifier.predictor.demos) == 5  # 1 per class * 5 classes

    def test_set_demonstrations(self):
        """Test setting demonstrations after initialization."""
        classifier = FewShotClassifier()
        assert len(classifier.predictor.demos) == 0

        demos = create_demonstration_examples(num_per_class=2)
        classifier.set_demonstrations(demos)
        assert len(classifier.predictor.demos) > 0

    def test_classify_returns_valid_tuple(self, sample_network_record):
        """Test that classify returns (attack_type, metadata) tuple."""
        demos = create_demonstration_examples(num_per_class=1)
        classifier = FewShotClassifier(demonstrations=demos)

        result = classifier.classify(sample_network_record)

        assert isinstance(result, tuple)
        assert len(result) == 2

        attack_type, metadata = result
        assert attack_type in ["normal", "dos", "probe", "r2l", "u2r"]
        assert isinstance(metadata, dict)
        assert metadata["technique"] == "few_shot"
        assert "num_demonstrations" in metadata

    def test_create_demonstration_examples(self):
        """Test demonstration example creation."""
        demos = create_demonstration_examples(num_per_class=1)

        assert len(demos) == 5  # One per class
        assert all(isinstance(demo, dspy.Example) for demo in demos)

        # Check that all attack types are represented
        attack_types = [demo.attack_type for demo in demos if hasattr(demo, "attack_type")]
        assert set(attack_types) == {"normal", "dos", "probe", "r2l", "u2r"}


class TestChainOfThoughtClassifier:
    """Tests for ChainOfThoughtClassifier."""

    def test_initialization(self):
        """Test that ChainOfThoughtClassifier initializes correctly."""
        classifier = ChainOfThoughtClassifier()
        assert classifier.name == "ChainOfThoughtClassifier"
        assert hasattr(classifier, "predictor")

    def test_classify_returns_valid_tuple(self, sample_network_record):
        """Test that classify returns (attack_type, metadata) tuple with reasoning."""
        classifier = ChainOfThoughtClassifier()

        result = classifier.classify(sample_network_record)

        assert isinstance(result, tuple)
        assert len(result) == 2

        attack_type, metadata = result
        assert attack_type in ["normal", "dos", "probe", "r2l", "u2r"]
        assert isinstance(metadata, dict)
        assert metadata["technique"] == "chain_of_thought"
        assert "reasoning" in metadata
        # Reasoning might be empty if mock, but field should exist
        assert isinstance(metadata["reasoning"], str)


class TestSelfConsistencyClassifier:
    """Tests for SelfConsistencyClassifier."""

    def test_initialization_default_params(self):
        """Test initialization with default parameters from settings."""
        classifier = SelfConsistencyClassifier()
        assert classifier.name == "SelfConsistencyClassifier"
        assert hasattr(classifier, "n_samples")
        assert hasattr(classifier, "temperature")
        assert classifier.n_samples >= 3
        assert 0.0 <= classifier.temperature <= 2.0

    def test_initialization_custom_params(self):
        """Test initialization with custom parameters."""
        classifier = SelfConsistencyClassifier(n_samples=3, temperature=0.5)
        assert classifier.n_samples == 3
        assert classifier.temperature == 0.5

    def test_classify_returns_valid_tuple(self, sample_network_record):
        """Test that classify returns (attack_type, metadata) tuple with voting info."""
        # Use small n_samples for faster testing
        classifier = SelfConsistencyClassifier(n_samples=3, temperature=0.7)

        result = classifier.classify(sample_network_record)

        assert isinstance(result, tuple)
        assert len(result) == 2

        attack_type, metadata = result
        assert attack_type in ["normal", "dos", "probe", "r2l", "u2r"]
        assert isinstance(metadata, dict)
        assert metadata["technique"] == "self_consistency"
        assert "n_samples" in metadata
        assert "all_predictions" in metadata
        assert "vote_distribution" in metadata
        assert "confidence" in metadata

        # Check that we got the expected number of samples
        assert len(metadata["all_predictions"]) == 3

        # Check that confidence is a valid probability
        assert 0.0 <= metadata["confidence"] <= 1.0


@pytest.mark.unit
class TestBaseClassifier:
    """Tests for base classifier interface."""

    def test_all_classifiers_have_classify_method(self):
        """Verify all classifiers implement the classify method."""
        classifiers = [
            ZeroShotClassifier(),
            FewShotClassifier(),
            ChainOfThoughtClassifier(),
            SelfConsistencyClassifier(n_samples=3),
        ]

        for classifier in classifiers:
            assert hasattr(classifier, "classify")
            assert callable(classifier.classify)

    def test_all_classifiers_have_name_attribute(self):
        """Verify all classifiers have a name attribute."""
        classifiers = [
            ZeroShotClassifier(),
            FewShotClassifier(),
            ChainOfThoughtClassifier(),
            SelfConsistencyClassifier(n_samples=3),
        ]

        for classifier in classifiers:
            assert hasattr(classifier, "name")
            assert isinstance(classifier.name, str)
            assert len(classifier.name) > 0
