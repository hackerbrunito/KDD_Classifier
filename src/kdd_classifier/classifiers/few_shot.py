"""Few-shot classifier implementation.

Few-shot learning: The model learns from a small set of demonstration examples
included in the prompt. This helps the model understand the specific task better
through concrete examples.

Advantages:
- Provides concrete examples of input-output pairs
- Helps model understand domain-specific patterns
- Can guide output format and reasoning style
- Often significantly improves over zero-shot

Limitations:
- Requires careful selection of demonstration examples
- Prompt size increases with number of examples
- Example quality/diversity critically impacts performance
"""

import dspy
from loguru import logger

from kdd_classifier.classifiers.base import BaseClassifier
from kdd_classifier.classifiers.signatures import AttackType, KDDClassificationSignature


class FewShotClassifier(BaseClassifier):
    """Few-shot network intrusion classifier with demonstration examples.

    This classifier enhances the zero-shot approach by including demonstration
    examples in the prompt. The model learns from these examples to better
    understand the classification patterns.

    The demonstrations are formatted as input-output pairs and prepended to
    the actual query, showing the model how to map network records to categories.

    Example:
        >>> # Create classifier with demonstrations
        >>> classifier = FewShotClassifier()
        >>>
        >>> # Set demonstration examples
        >>> demos = [
        ...     dspy.Example(
        ...         network_record="duration=0, protocol=tcp, service=http, ...",
        ...         attack_type="normal"
        ...     ).with_inputs("network_record"),
        ...     dspy.Example(
        ...         network_record="duration=0, protocol=tcp, flag=REJ, count=255, ...",
        ...         attack_type="dos"
        ...     ).with_inputs("network_record"),
        ... ]
        >>> classifier.set_demonstrations(demos)
        >>>
        >>> # Classify with examples in context
        >>> prediction, metadata = classifier.classify("Network Connection: ...")
    """

    def __init__(self, demonstrations: list[dspy.Example] | None = None) -> None:
        """Initialize the few-shot classifier.

        Args:
            demonstrations: Optional list of demonstration examples. Can also be
                          set later using set_demonstrations().

        Note:
            Each demonstration must be a dspy.Example with 'network_record' and
            'attack_type' fields, and must call .with_inputs("network_record")
            to mark which fields are inputs.
        """
        super().__init__()

        # dspy.Predict can accept demonstrations that will be included in prompt
        self.predictor = dspy.Predict(KDDClassificationSignature)

        # Set demonstrations if provided
        if demonstrations is not None:
            self.set_demonstrations(demonstrations)
        else:
            self.predictor.demos = []

        logger.debug(
            f"FewShotClassifier initialized with {len(self.predictor.demos)} demonstrations"
        )

    def set_demonstrations(self, demonstrations: list[dspy.Example]) -> None:
        """Set or update the demonstration examples.

        This method allows changing the examples after initialization, which is
        useful for:
        - Experimentation with different example sets
        - Dynamic example selection based on the query
        - A/B testing different demonstration strategies

        Args:
            demonstrations: List of dspy.Example objects with network_record
                          and attack_type fields

        Example:
            >>> classifier = FewShotClassifier()
            >>> demos = create_demonstration_examples()
            >>> classifier.set_demonstrations(demos)
        """
        # Validate demonstrations
        for i, demo in enumerate(demonstrations):
            if not hasattr(demo, "network_record") or not hasattr(demo, "attack_type"):
                raise ValueError(
                    f"Demonstration {i} missing required fields: "
                    "network_record and/or attack_type"
                )

        self.predictor.demos = demonstrations

        logger.info(f"Updated demonstrations: {len(demonstrations)} examples")
        logger.debug(
            f"Demonstration classes: "
            f"{[demo.attack_type for demo in demonstrations if hasattr(demo, 'attack_type')]}"
        )

    def classify(self, network_record: str) -> tuple[AttackType, dict]:
        """Classify a network record using few-shot learning.

        The demonstrations are automatically prepended to the prompt by DSPy,
        showing the model examples of how to classify similar records.

        Args:
            network_record: Formatted string describing the network connection

        Returns:
            Tuple of (predicted_attack_type, metadata_dict)
            Metadata includes:
            - technique: "few_shot"
            - num_demonstrations: Number of examples used
            - raw_prediction: Full DSPy prediction object

        Example:
            >>> classifier = FewShotClassifier(demonstrations=demos)
            >>> prediction, meta = classifier.classify("Network Connection: ...")
            >>> print(f"Used {meta['num_demonstrations']} examples")
        """
        logger.debug(
            f"Few-shot classification with {len(self.predictor.demos)} demonstrations"
        )

        # DSPy will automatically format the demonstrations and include them in the prompt
        prediction = self.predictor(network_record=network_record)

        attack_type: AttackType = prediction.attack_type

        # Validate prediction
        valid_categories = ["normal", "dos", "probe", "r2l", "u2r"]
        if attack_type not in valid_categories:
            logger.warning(
                f"Invalid prediction '{attack_type}', defaulting to 'normal'. "
                f"Valid categories: {valid_categories}"
            )
            attack_type = "normal"

        metadata = {
            "technique": "few_shot",
            "num_demonstrations": len(self.predictor.demos),
            "raw_prediction": prediction,
        }

        logger.debug(f"Prediction: {attack_type}")

        return attack_type, metadata


def create_demonstration_examples(num_per_class: int = 2) -> list[dspy.Example]:
    """Create demonstration examples for few-shot learning.

    This function creates representative examples for each attack category.
    These examples are hand-crafted to be clear, diverse, and illustrative
    of the key patterns for each category.

    Args:
        num_per_class: Number of demonstrations per attack category

    Returns:
        List of dspy.Example objects ready to use as demonstrations

    Note:
        In practice, you might want to:
        - Select examples using DSPy's BootstrapFewShot optimizer
        - Sample diverse examples from the training set
        - Manually curate the best examples based on clarity
    """
    # Hand-crafted demonstration examples (simplified for illustration)
    examples = []

    if num_per_class >= 1:
        # Normal example 1: Standard HTTP connection
        examples.append(
            dspy.Example(
                network_record="""Network Connection:
- Duration: 0 seconds
- Protocol: tcp
- Service: http
- Flag: SF
- Bytes sent: 215
- Bytes received: 45076
- Land attack indicator: 0
- Wrong fragments: 0
- Urgent packets: 0
- Hot indicators: 0
- Failed login attempts: 0
- Successfully logged in: 1
- Compromised conditions: 0
- Root shell obtained: 0
- Su attempted: 0
- Root access count: 0
- File creations: 0
- Shells spawned: 0
- Access file operations: 0
- Connections to same service: 1
- SYN error rate: 0.00
- REJ error rate: 0.00
- Same service rate: 1.00
- Different service rate: 0.00""",
                attack_type="normal",
            ).with_inputs("network_record")
        )

        # DoS example 1: SYN flood (neptune)
        examples.append(
            dspy.Example(
                network_record="""Network Connection:
- Duration: 0 seconds
- Protocol: tcp
- Service: private
- Flag: REJ
- Bytes sent: 0
- Bytes received: 0
- Land attack indicator: 0
- Wrong fragments: 0
- Urgent packets: 0
- Hot indicators: 0
- Failed login attempts: 0
- Successfully logged in: 0
- Compromised conditions: 0
- Root shell obtained: 0
- Su attempted: 0
- Root access count: 0
- File creations: 0
- Shells spawned: 0
- Access file operations: 0
- Connections to same service: 255
- SYN error rate: 1.00
- REJ error rate: 0.00
- Same service rate: 1.00
- Different service rate: 0.00""",
                attack_type="dos",
            ).with_inputs("network_record")
        )

        # Probe example 1: Port sweep
        examples.append(
            dspy.Example(
                network_record="""Network Connection:
- Duration: 1 seconds
- Protocol: tcp
- Service: private
- Flag: S0
- Bytes sent: 0
- Bytes received: 0
- Land attack indicator: 0
- Wrong fragments: 0
- Urgent packets: 0
- Hot indicators: 0
- Failed login attempts: 0
- Successfully logged in: 0
- Compromised conditions: 0
- Root shell obtained: 0
- Su attempted: 0
- Root access count: 0
- File creations: 0
- Shells spawned: 0
- Access file operations: 0
- Connections to same service: 30
- SYN error rate: 1.00
- REJ error rate: 0.00
- Same service rate: 0.03
- Different service rate: 0.97""",
                attack_type="probe",
            ).with_inputs("network_record")
        )

        # R2L example 1: Password guessing
        examples.append(
            dspy.Example(
                network_record="""Network Connection:
- Duration: 0 seconds
- Protocol: tcp
- Service: ftp
- Flag: SF
- Bytes sent: 5
- Bytes received: 464
- Land attack indicator: 0
- Wrong fragments: 0
- Urgent packets: 0
- Hot indicators: 0
- Failed login attempts: 3
- Successfully logged in: 0
- Compromised conditions: 0
- Root shell obtained: 0
- Su attempted: 0
- Root access count: 0
- File creations: 0
- Shells spawned: 0
- Access file operations: 0
- Connections to same service: 1
- SYN error rate: 0.00
- REJ error rate: 1.00
- Same service rate: 1.00
- Different service rate: 0.00""",
                attack_type="r2l",
            ).with_inputs("network_record")
        )

        # U2R example 1: Buffer overflow
        examples.append(
            dspy.Example(
                network_record="""Network Connection:
- Duration: 0 seconds
- Protocol: tcp
- Service: telnet
- Flag: SF
- Bytes sent: 1196
- Bytes received: 1184
- Land attack indicator: 0
- Wrong fragments: 0
- Urgent packets: 0
- Hot indicators: 0
- Failed login attempts: 0
- Successfully logged in: 1
- Compromised conditions: 3
- Root shell obtained: 1
- Su attempted: 1
- Root access count: 2
- File creations: 0
- Shells spawned: 0
- Access file operations: 0
- Connections to same service: 1
- SYN error rate: 0.00
- REJ error rate: 0.00
- Same service rate: 1.00
- Different service rate: 0.00""",
                attack_type="u2r",
            ).with_inputs("network_record")
        )

    if num_per_class >= 2:
        # Add second examples for each category
        # (In a real implementation, you'd have more diverse examples)
        pass

    logger.info(f"Created {len(examples)} demonstration examples")
    return examples
