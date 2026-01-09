"""Abstract base class for all classifiers.

This module defines the common interface that all prompting technique
implementations must follow, ensuring consistency and testability.
"""

from abc import ABC, abstractmethod

import dspy

from kdd_classifier.classifiers.signatures import AttackType


class BaseClassifier(ABC):
    """Abstract base class for KDD classifiers.

    All classifier implementations (zero-shot, few-shot, CoT, self-consistency)
    must inherit from this class and implement the classify method.

    This ensures a consistent interface for evaluation and comparison.
    """

    def __init__(self) -> None:
        """Initialize the base classifier.

        Subclasses should call super().__init__() and then initialize their
        specific DSPy modules.
        """
        self.name = self.__class__.__name__

    @abstractmethod
    def classify(self, network_record: str) -> tuple[AttackType, dict]:
        """Classify a network connection record.

        Args:
            network_record: Formatted string describing the network connection

        Returns:
            Tuple of (predicted_attack_type, metadata_dict) where metadata
            can include additional information like reasoning, confidence, etc.

        Example:
            >>> classifier = ZeroShotClassifier()
            >>> prediction, metadata = classifier.classify(record_str)
            >>> print(f"Prediction: {prediction}")
            >>> print(f"Metadata: {metadata}")
        """
        pass

    def __repr__(self) -> str:
        """String representation of the classifier."""
        return f"{self.name}()"
