"""KDD Classifier - Network Intrusion Detection with Prompt Engineering.

This package implements a network intrusion classifier using prompt engineering
techniques (zero-shot, few-shot, chain-of-thought, self-consistency) with the
DSPy framework on the KDD Cup 1999 dataset.

Educational project for Master's in AI Applied to Cybersecurity (UCAM).
"""

__version__ = "0.1.0"
__author__ = "Estudiante UCAM"

from kdd_classifier.classifiers import (
    ChainOfThoughtClassifier,
    FewShotClassifier,
    SelfConsistencyClassifier,
    ZeroShotClassifier,
)

__all__ = [
    "ZeroShotClassifier",
    "FewShotClassifier",
    "ChainOfThoughtClassifier",
    "SelfConsistencyClassifier",
]
