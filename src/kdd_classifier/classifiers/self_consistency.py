"""Self-Consistency classifier implementation.

Self-Consistency: Generate multiple independent reasoning paths with sampling
(temperature > 0), then select the most consistent answer via majority voting.

This technique was introduced in "Self-Consistency Improves Chain of Thought
Reasoning in Language Models" (Wang et al., 2022).

Advantages:
- Improves robustness by aggregating multiple samples
- Reduces impact of random errors or hallucinations
- Higher confidence when model agrees across samples
- Often achieves best accuracy among prompting techniques

Limitations:
- Significantly higher computational cost (N inferences instead of 1)
- Slower inference time
- Requires temperature > 0 for diversity (less deterministic)
"""

from collections import Counter

import dspy
from loguru import logger

from kdd_classifier.classifiers.base import BaseClassifier
from kdd_classifier.classifiers.signatures import (
    AttackType,
    KDDClassificationWithReasoningSignature,
)
from kdd_classifier.config import settings


class SelfConsistencyClassifier(BaseClassifier):
    """Self-Consistency network intrusion classifier.

    This classifier implements self-consistency by:
    1. Running Chain-of-Thought N times with temperature > 0
    2. Collecting N different reasoning paths and predictions
    3. Taking a majority vote over the predictions
    4. Returning the most consistent answer

    The intuition is that the correct answer is more likely to appear
    consistently across different reasoning paths, while errors are random.

    Example:
        >>> classifier = SelfConsistencyClassifier(n_samples=5, temperature=0.7)
        >>> record = "Network Connection: duration=0, protocol=tcp, ..."
        >>> prediction, metadata = classifier.classify(record)
        >>> print(f"Vote distribution: {metadata['vote_distribution']}")
        >>> print(f"Confidence: {metadata['confidence']:.2%}")
        >>> print(f"Winner: {prediction}")
    """

    def __init__(
        self,
        n_samples: int | None = None,
        temperature: float | None = None,
    ) -> None:
        """Initialize the Self-Consistency classifier.

        Args:
            n_samples: Number of independent samples to generate for voting.
                      Uses settings.self_consistency_samples if None.
            temperature: Sampling temperature for diversity (higher = more varied).
                        Uses settings.self_consistency_temperature if None.

        Note:
            Higher n_samples increases robustness but also cost.
            Temperature should be > 0 for diversity (typically 0.5-0.8).
        """
        super().__init__()

        # Use settings defaults if not specified
        self.n_samples = n_samples if n_samples is not None else settings.self_consistency_samples
        self.temperature = (
            temperature if temperature is not None else settings.self_consistency_temperature
        )

        # Use ChainOfThought as base predictor for each sample
        # Self-consistency works best with reasoning
        self.predictor = dspy.ChainOfThought(KDDClassificationWithReasoningSignature)

        logger.debug(
            f"SelfConsistencyClassifier initialized: "
            f"n_samples={self.n_samples}, temperature={self.temperature}"
        )

    def classify(self, network_record: str) -> tuple[AttackType, dict]:
        """Classify using self-consistency (multiple samples + voting).

        Process:
        1. Set temperature to self.temperature for diversity
        2. Generate n_samples independent predictions with reasoning
        3. Collect all predictions and reasonings
        4. Count votes for each category
        5. Return majority winner with confidence score

        Args:
            network_record: Formatted string describing the network connection

        Returns:
            Tuple of (predicted_attack_type, metadata_dict)
            Metadata includes:
            - technique: "self_consistency"
            - n_samples: Number of samples generated
            - all_predictions: List of all individual predictions
            - all_reasonings: List of all reasoning texts
            - vote_distribution: Dict mapping category -> vote count
            - confidence: Proportion of votes for winning category
            - raw_predictions: List of all raw DSPy prediction objects

        Example:
            >>> classifier = SelfConsistencyClassifier(n_samples=5)
            >>> prediction, meta = classifier.classify("Network Connection: ...")
            >>> print(f"Individual votes: {meta['all_predictions']}")
            >>> print(f"Final answer: {prediction} ({meta['confidence']:.1%} confident)")
        """
        logger.debug(
            f"Self-consistency classification: generating {self.n_samples} samples "
            f"with temperature={self.temperature}"
        )

        # Store original temperature
        original_temp = dspy.settings.lm.kwargs.get("temperature", 0.0)

        # Set higher temperature for diversity across samples
        dspy.settings.lm.kwargs["temperature"] = self.temperature

        # Generate multiple independent predictions
        predictions: list[str] = []
        reasonings: list[str] = []
        raw_predictions: list[dspy.Prediction] = []

        try:
            for i in range(self.n_samples):
                logger.debug(f"Generating sample {i+1}/{self.n_samples}")

                # Each call generates a new reasoning path (due to temperature > 0)
                prediction = self.predictor(network_record=network_record)

                attack_type: str = prediction.attack_type
                reasoning: str = prediction.reasoning if hasattr(prediction, "reasoning") else ""

                predictions.append(attack_type)
                reasonings.append(reasoning)
                raw_predictions.append(prediction)

                logger.debug(f"Sample {i+1}: {attack_type}")

        finally:
            # Restore original temperature
            dspy.settings.lm.kwargs["temperature"] = original_temp

        # Count votes
        vote_counts = Counter(predictions)
        logger.debug(f"Vote distribution: {dict(vote_counts)}")

        # Get winner (most common prediction)
        winner, max_votes = vote_counts.most_common(1)[0]

        # Calculate confidence as proportion of votes
        confidence = max_votes / self.n_samples

        # Validate winner
        valid_categories = ["normal", "dos", "probe", "r2l", "u2r"]
        if winner not in valid_categories:
            logger.warning(
                f"Invalid winning prediction '{winner}', using fallback. "
                f"Vote distribution: {dict(vote_counts)}"
            )
            # Fallback: use most common valid category
            valid_predictions = [p for p in predictions if p in valid_categories]
            if valid_predictions:
                winner = Counter(valid_predictions).most_common(1)[0][0]
            else:
                winner = "normal"

        metadata = {
            "technique": "self_consistency",
            "n_samples": self.n_samples,
            "temperature": self.temperature,
            "all_predictions": predictions,
            "all_reasonings": reasonings,
            "vote_distribution": dict(vote_counts),
            "confidence": confidence,
            "raw_predictions": raw_predictions,
        }

        logger.info(
            f"Self-consistency result: {winner} "
            f"(confidence: {confidence:.1%}, votes: {max_votes}/{self.n_samples})"
        )

        return winner, metadata
