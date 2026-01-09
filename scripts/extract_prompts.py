#!/usr/bin/env python3
"""Extract actual prompts used by DSPy by inspecting the compiled signatures.

Since DSPy doesn't expose prompts directly, we inspect the signature
and reconstruct what DSPy sends to the LLM.
"""

import dspy
from kdd_classifier.classifiers import (
    ChainOfThoughtClassifier,
    FewShotClassifier,
    ZeroShotClassifier,
)
from kdd_classifier.classifiers.few_shot import create_demonstration_examples
from kdd_classifier.classifiers.signatures import (
    KDDClassificationSignature,
    KDDClassificationWithReasoningSignature,
)
from kdd_classifier.config import settings
from kdd_classifier.data import format_network_record, load_test_dataset


def setup_dspy():
    """Configure DSPy."""
    lm = dspy.LM(
        model=settings.model_name,
        api_base=settings.api_base,
        temperature=0.0,
    )
    dspy.configure(lm=lm)
    return lm


def get_sample():
    """Get a sample record."""
    df = load_test_dataset()
    sample = df.iloc[0]
    record = format_network_record(sample)
    true_label = sample["attack_category"]
    return record, true_label


def extract_signature_prompt(signature_class):
    """Extract the prompt structure from a DSPy Signature.

    DSPy Signatures contain:
    - Docstring (task description)
    - Input fields with descriptions
    - Output fields with descriptions

    This reconstructs what DSPy converts into a prompt.
    """
    sig = signature_class

    prompt = []

    # Add docstring (task description)
    if sig.__doc__:
        prompt.append("=== TASK DESCRIPTION ===\n")
        prompt.append(sig.__doc__.strip())
        prompt.append("\n")

    # Add input fields
    prompt.append("\n=== INPUT FIELDS ===\n")
    for field_name, field_info in sig.input_fields.items():
        prompt.append(f"\nField: {field_name}")
        if hasattr(field_info, 'desc') and field_info.desc:
            prompt.append(f"Description: {field_info.desc}")
        prompt.append("")

    # Add output fields
    prompt.append("\n=== OUTPUT FIELDS ===\n")
    for field_name, field_info in sig.output_fields.items():
        prompt.append(f"\nField: {field_name}")
        if hasattr(field_info, 'desc') and field_info.desc:
            prompt.append(f"Description: {field_info.desc}")
        prompt.append("")

    return "\n".join(prompt)


def document_zero_shot(record, true_label):
    """Document Zero-Shot approach."""
    output = []
    output.append("\n" + "=" * 80)
    output.append("TECHNIQUE 1: ZERO-SHOT")
    output.append("=" * 80 + "\n")

    output.append("DESCRIPTION:")
    output.append("Baseline approach with no examples, only task description.\n")

    output.append("SIGNATURE STRUCTURE:")
    output.append("-" * 80)
    prompt_structure = extract_signature_prompt(KDDClassificationSignature)
    output.append(prompt_structure)
    output.append("-" * 80)

    output.append("\nEXAMPLE INPUT:")
    output.append(f"True Label: {true_label}")
    output.append(record[:300] + "...")

    output.append("\nNOTE:")
    output.append("DSPy converts the above signature into a prompt that includes:")
    output.append("1. The task description (docstring)")
    output.append("2. Descriptions of attack categories")
    output.append("3. Input field description")
    output.append("4. The actual network record")
    output.append("5. A prompt for the model to output the attack_type")

    return "\n".join(output)


def document_few_shot(record, true_label):
    """Document Few-Shot approach."""
    output = []
    output.append("\n" + "=" * 80)
    output.append("TECHNIQUE 2: FEW-SHOT")
    output.append("=" * 80 + "\n")

    output.append("DESCRIPTION:")
    output.append("Same signature as Zero-Shot, but with demonstration examples prepended.\n")

    output.append("SIGNATURE: Same as Zero-Shot (KDDClassificationSignature)\n")

    output.append("DEMONSTRATION EXAMPLES:")
    output.append("-" * 80)

    demos = create_demonstration_examples(num_per_class=1)
    for i, demo in enumerate(demos, 1):
        output.append(f"\nExample {i}:")
        output.append(f"Input: {demo.network_record[:150]}...")
        output.append(f"Output: {demo.attack_type}")

    output.append("-" * 80)

    output.append("\nPROMPT STRUCTURE:")
    output.append("DSPy prepends the demonstrations before the actual query:")
    output.append("1. [Task description]")
    output.append("2. [Example 1: normal]")
    output.append("3. [Example 2: dos]")
    output.append("4. [Example 3: probe]")
    output.append("5. [Example 4: r2l]")
    output.append("6. [Example 5: u2r]")
    output.append("7. [Actual input to classify]")

    return "\n".join(output)


def document_chain_of_thought(record, true_label):
    """Document Chain-of-Thought approach."""
    output = []
    output.append("\n" + "=" * 80)
    output.append("TECHNIQUE 3: CHAIN-OF-THOUGHT")
    output.append("=" * 80 + "\n")

    output.append("DESCRIPTION:")
    output.append("Extended signature that adds a 'reasoning' field before classification.\n")

    output.append("SIGNATURE STRUCTURE:")
    output.append("-" * 80)
    prompt_structure = extract_signature_prompt(KDDClassificationWithReasoningSignature)
    output.append(prompt_structure)
    output.append("-" * 80)

    output.append("\nKEY DIFFERENCE vs Zero-Shot:")
    output.append("The signature now has TWO output fields:")
    output.append("1. 'reasoning' - Step-by-step analysis (generated first)")
    output.append("2. 'attack_type' - Final classification (based on reasoning)")

    output.append("\nREASONING PROMPT:")
    output.append("The model is asked to consider:")
    output.append("1) What are the key suspicious indicators?")
    output.append("2) What patterns match known attack types?")
    output.append("3) Are there any anomalies in the connection?")
    output.append("4) What is the most likely classification based on the evidence?")

    output.append("\nThis forces the model to:")
    output.append("- Analyze features explicitly before deciding")
    output.append("- Not default to 'normal' without reasoning")
    output.append("- Identify specific patterns (high connection counts, error rates, etc.)")

    return "\n".join(output)


def document_self_consistency(record, true_label):
    """Document Self-Consistency approach."""
    output = []
    output.append("\n" + "=" * 80)
    output.append("TECHNIQUE 4: SELF-CONSISTENCY")
    output.append("=" * 80 + "\n")

    output.append("DESCRIPTION:")
    output.append("Runs Chain-of-Thought multiple times (N=5) with temperature=0.7")
    output.append("and takes a majority vote.\n")

    output.append("SIGNATURE: Same as Chain-of-Thought (KDDClassificationWithReasoningSignature)\n")

    output.append("EXECUTION PROCESS:")
    output.append("-" * 80)
    output.append("For each sample:")
    output.append("  1. Run CoT inference → Get prediction_1 + reasoning_1")
    output.append("  2. Run CoT inference → Get prediction_2 + reasoning_2")
    output.append("  3. Run CoT inference → Get prediction_3 + reasoning_3")
    output.append("  4. Run CoT inference → Get prediction_4 + reasoning_4")
    output.append("  5. Run CoT inference → Get prediction_5 + reasoning_5")
    output.append("  6. Count votes: {dos: 3, normal: 1, probe: 1}")
    output.append("  7. Return majority: dos (confidence: 60%)")
    output.append("-" * 80)

    output.append("\nKEY PARAMETERS:")
    output.append("- N samples: 5")
    output.append("- Temperature: 0.7 (higher than CoT's 0.0)")
    output.append("- Voting: Majority (no weighting)")

    output.append("\nWHY IT DIDN'T WORK:")
    output.append("- Temperature 0.7 introduced bias toward 'normal'")
    output.append("- Errors are systematic (not random), so voting didn't help")
    output.append("- DoS predictions became inconsistent across samples")

    return "\n".join(output)


def main():
    """Generate prompt documentation."""
    print("\n" + "=" * 80)
    print("EXTRACTING DSPy PROMPT STRUCTURES")
    print("=" * 80)

    # Setup
    lm = setup_dspy()
    record, true_label = get_sample()

    print(f"\nUsing sample with true label: {true_label}")
    print("Generating documentation...\n")

    # Generate documentation
    sections = []
    sections.append(document_zero_shot(record, true_label))
    sections.append(document_few_shot(record, true_label))
    sections.append(document_chain_of_thought(record, true_label))
    sections.append(document_self_consistency(record, true_label))

    # Combine all sections
    full_doc = "\n".join(sections)

    # Save to file
    output_file = "reports/PROMPT_STRUCTURES.txt"
    with open(output_file, "w") as f:
        f.write("=" * 80 + "\n")
        f.write("DSPy PROMPT STRUCTURES - KDD Classifier\n")
        f.write("=" * 80 + "\n")
        f.write("\nNOTE: DSPy abstracts prompt generation. This document shows:\n")
        f.write("- The Signature structures used\n")
        f.write("- How DSPy converts them into prompts\n")
        f.write("- Key differences between techniques\n")
        f.write("\nThe actual prompts sent to Ollama are compiled versions of these structures.\n")
        f.write("\n")
        f.write(full_doc)

    print(f"✓ Documentation saved to: {output_file}\n")

    # Print summary
    print("=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print("\nDSPy Signatures define the INTERFACE, not the exact prompt.")
    print("DSPy compiles Signatures into model-specific prompts at runtime.")
    print("\nWhat we documented:")
    print("  1. Signature structures (docstrings, field descriptions)")
    print("  2. How demonstrations are added (Few-Shot)")
    print("  3. How reasoning is structured (CoT)")
    print("  4. How voting works (Self-Consistency)")
    print("\nFor your memoria PDF, use:")
    print("  - The Signature classes (from signatures.py)")
    print("  - The descriptions in PROMPT_STRUCTURES.txt")
    print("  - Emphasize that DSPy abstracts away manual prompt engineering")
    print("=" * 80 + "\n")


if __name__ == "__main__":
    main()
