#!/usr/bin/env python3
"""Inspect DSPy's internal history to extract actual prompts sent to LLM.

DSPy's LM class maintains a 'history' attribute that logs all interactions.
This script demonstrates how to access it and extract the prompts.
"""

import json
from pathlib import Path

import dspy
from kdd_classifier.classifiers import ZeroShotClassifier, ChainOfThoughtClassifier
from kdd_classifier.config import settings
from kdd_classifier.data import format_network_record, load_test_dataset


def setup_dspy():
    """Configure DSPy with Ollama."""
    lm = dspy.LM(
        model=settings.model_name,
        api_base=settings.api_base,
        temperature=0.0,
        max_tokens=500,
    )
    dspy.configure(lm=lm)
    return lm


def get_sample_record():
    """Get a sample network record for testing."""
    df = load_test_dataset()
    sample = df.iloc[0]
    record = format_network_record(sample)
    true_label = sample["attack_category"]
    return record, true_label


def inspect_lm_history(lm, technique_name: str):
    """Inspect and print the LM history after classification."""
    print("\n" + "=" * 80)
    print(f"INSPECTING DSPy HISTORY: {technique_name.upper()}")
    print("=" * 80)

    print(f"\nTotal history entries: {len(lm.history)}")

    if not lm.history:
        print("⚠️  History is empty!")
        return None

    # Get the last entry (most recent LLM call)
    last_entry = lm.history[-1]

    print(f"\nHistory entry keys: {list(last_entry.keys())}")
    print("\n" + "-" * 80)
    print("PROMPT SENT TO LLM:")
    print("-" * 80)

    # DSPy history structure varies, try different keys
    prompt = None
    if "prompt" in last_entry:
        prompt = last_entry["prompt"]
    elif "messages" in last_entry:
        # For chat models, messages is a list of dicts
        messages = last_entry["messages"]
        print(f"\nMessages format (chat model):")
        for i, msg in enumerate(messages):
            print(f"\n[Message {i+1}]")
            print(f"Role: {msg.get('role', 'unknown')}")
            print(f"Content: {msg.get('content', '')[:500]}...")
        prompt = messages
    elif "inputs" in last_entry:
        prompt = last_entry["inputs"]

    if prompt:
        if isinstance(prompt, str):
            print(prompt)
        elif isinstance(prompt, list):
            print(json.dumps(prompt, indent=2))
        else:
            print(f"Unknown prompt format: {type(prompt)}")
    else:
        print("⚠️  Could not find prompt in history entry")
        print(f"\nFull entry structure:")
        print(json.dumps(last_entry, indent=2, default=str))

    print("\n" + "-" * 80)
    print("RESPONSE FROM LLM:")
    print("-" * 80)

    if "response" in last_entry:
        response = last_entry["response"]
        print(response)
    elif "outputs" in last_entry:
        outputs = last_entry["outputs"]
        print(outputs)
    else:
        print("⚠️  Could not find response in history entry")

    print("\n" + "=" * 80 + "\n")

    return last_entry


def save_history_to_file(lm, output_path: Path):
    """Save the entire LM history to a JSON file."""
    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w") as f:
        json.dump(lm.history, f, indent=2, default=str)

    print(f"✓ Full history saved to: {output_path}")


def main():
    """Main function to inspect DSPy history."""
    print("\n" + "=" * 80)
    print("EXTRACTING ACTUAL PROMPTS FROM DSPy HISTORY")
    print("=" * 80)

    # Setup
    lm = setup_dspy()
    record, true_label = get_sample_record()

    print(f"\nSample true label: {true_label}")
    print(f"Record preview: {record[:150]}...")

    # Test 1: Zero-Shot
    print("\n\n" + "█" * 80)
    print("TEST 1: ZERO-SHOT")
    print("█" * 80)

    classifier1 = ZeroShotClassifier()
    prediction1, metadata1 = classifier1.classify(record)

    print(f"\nPrediction: {prediction1}")

    entry1 = inspect_lm_history(lm, "Zero-Shot")

    # Save Zero-Shot history
    save_history_to_file(lm, Path("reports/zero_shot_history.json"))

    # Clear history for next test
    lm.history.clear()

    # Test 2: Chain-of-Thought
    print("\n\n" + "█" * 80)
    print("TEST 2: CHAIN-OF-THOUGHT")
    print("█" * 80)

    classifier2 = ChainOfThoughtClassifier()
    prediction2, metadata2 = classifier2.classify(record)

    print(f"\nPrediction: {prediction2}")
    print(f"Reasoning: {metadata2.get('reasoning', 'N/A')[:200]}...")

    entry2 = inspect_lm_history(lm, "Chain-of-Thought")

    # Save CoT history
    save_history_to_file(lm, Path("reports/cot_history.json"))

    print("\n" + "=" * 80)
    print("SUMMARY")
    print("=" * 80)
    print("\n✅ DSPy DOES maintain a history of LLM calls!")
    print("\nThe 'lm.history' attribute contains:")
    print("  - All prompts sent to the LLM")
    print("  - All responses received")
    print("  - Metadata about each call")
    print("\nHistory files saved to:")
    print("  - reports/zero_shot_history.json")
    print("  - reports/cot_history.json")
    print("\n💡 To extract prompts from evaluation runs:")
    print("  1. Access the LM object: dspy.settings.lm")
    print("  2. Iterate over dspy.settings.lm.history")
    print("  3. Extract prompts from each entry")
    print("\n" + "=" * 80 + "\n")


if __name__ == "__main__":
    main()
