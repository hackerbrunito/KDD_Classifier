"""Zero-shot classifier implementation.

Zero-shot learning: The model classifies based solely on the task description
in the signature, without any demonstration examples. This serves as the baseline.

Advantages:
- Simplest approach, minimal prompt engineering
- No need to select/curate demonstration examples
- Fast inference (minimal prompt size)

Limitations:
- Model relies entirely on pre-trained knowledge
- May struggle with domain-specific patterns
- No guidance on output format or reasoning style
"""

import dspy
from loguru import logger

from kdd_classifier.classifiers.base import BaseClassifier
from kdd_classifier.classifiers.signatures import AttackType, KDDClassificationSignature


class ZeroShotClassifier(BaseClassifier):
    """Zero-shot network intrusion classifier.

    This classifier uses only the signature description (no examples) to guide
    the language model. It represents the baseline performance that can be
    achieved with pure task description.

    The model must infer the classification patterns from:
    1. The task description in the signature docstring
    2. The field descriptions (network_record, attack_type)
    3. Its pre-trained knowledge of network security

    Example:
        >>> classifier = ZeroShotClassifier()
        >>> record = "Network Connection: duration=0, protocol=tcp, ..."
        >>> prediction, metadata = classifier.classify(record)
        >>> print(f"Predicted: {prediction}")
    """

    def __init__(self) -> None:
        """Initialize the zero-shot classifier with DSPy Predict module."""
        super().__init__()

        # dspy.Predict uses the signature without demonstrations
        # The prompt is constructed from the signature's docstring and field descriptions
        self.predictor = dspy.Predict(KDDClassificationSignature)

        logger.debug("ZeroShotClassifier initialized")

    def classify(self, network_record: str) -> tuple[AttackType, dict]:
        """Classify a network record without using any examples.

        Args:
            network_record: Formatted string describing the network connection

        Returns:
            Tuple of (predicted_attack_type, metadata_dict)
            Metadata includes:
            - technique: "zero_shot"
            - raw_prediction: Full DSPy prediction object

        Example:
            >>> classifier = ZeroShotClassifier()
            >>> prediction, meta = classifier.classify("Network Connection: ...")
            >>> assert prediction in ["normal", "dos", "probe", "r2l", "u2r"]
        """
        logger.debug(f"Zero-shot classification for record: {network_record[:100]}...")

        # Call the DSPy predictor
        # This will construct a prompt from the signature and send it to the LM
        prediction = self.predictor(network_record=network_record)

        # Extract the attack_type from the prediction
        attack_type: AttackType = prediction.attack_type

        # Validate the prediction is one of the valid categories
        valid_categories = ["normal", "dos", "probe", "r2l", "u2r"]
        if attack_type not in valid_categories:
            logger.warning(
                f"Invalid prediction '{attack_type}', defaulting to 'normal'. "
                f"Valid categories: {valid_categories}"
            )
            attack_type = "normal"

        metadata = {
            "technique": "zero_shot",
            "raw_prediction": prediction,
        }

        logger.debug(f"Prediction: {attack_type}")

        return attack_type, metadata
