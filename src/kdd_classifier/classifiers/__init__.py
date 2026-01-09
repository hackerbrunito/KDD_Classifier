"""Classifier modules implementing different prompting techniques."""

from kdd_classifier.classifiers.chain_of_thought import ChainOfThoughtClassifier
from kdd_classifier.classifiers.few_shot import FewShotClassifier
from kdd_classifier.classifiers.self_consistency import SelfConsistencyClassifier
from kdd_classifier.classifiers.zero_shot import ZeroShotClassifier

__all__ = [
    "ZeroShotClassifier",
    "FewShotClassifier",
    "ChainOfThoughtClassifier",
    "SelfConsistencyClassifier",
]
