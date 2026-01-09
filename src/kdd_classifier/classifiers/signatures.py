"""DSPy Signatures for KDD network intrusion classification.

This module defines the declarative signatures that DSPy uses to construct
prompts for the language model. Signatures specify the interface (inputs/outputs)
without dictating the exact prompt implementation.

DSPy philosophy: "Programming, not prompting"
- Signature = interface (what to do)
- DSPy compiler = implementation (how to say it)
"""

from typing import Literal

import dspy

# Type alias for the 5 attack categories in KDD Cup 1999
AttackType = Literal["normal", "dos", "probe", "r2l", "u2r"]


class KDDClassificationSignature(dspy.Signature):
    """Classify a network connection record from KDD Cup 1999 dataset.

    This signature defines the task of classifying network traffic into one of
    5 categories based on connection characteristics. The model receives a
    structured description of network features and must predict the attack type.

    ATTACK CATEGORIES:

    1. 'normal': Legitimate network traffic with no malicious activity
       Examples: standard HTTP requests, FTP transfers, email

    2. 'dos' (Denial of Service): Attacks that overwhelm system resources
       Patterns to detect:
       - High connection counts to same service
       - Many rejected connections (REJ flag)
       - SYN floods (S0 flag with high count)
       - Abnormally high error rates
       Examples: neptune, smurf, back, teardrop, pod, land

    3. 'probe': Reconnaissance/scanning to gather information
       Patterns to detect:
       - Connections to multiple different services
       - Port sweeps (many connections, different ports)
       - IP sweeps (scanning IP ranges)
       - Low data transfer (reconnaissance phase)
       Examples: portsweep, ipsweep, nmap, satan

    4. 'r2l' (Remote to Local): Unauthorized remote access attempts
       Patterns to detect:
       - Multiple failed login attempts
       - Unusual service access patterns
       - FTP/SMTP exploits
       - Password guessing indicators
       Examples: guess_passwd, ftp_write, imap, multihop, phf

    5. 'u2r' (User to Root): Privilege escalation attacks
       Patterns to detect:
       - Root shell obtained (root_shell=1)
       - High number of root accesses
       - Su attempted
       - Compromised conditions indicators
       - Buffer overflow patterns
       Examples: buffer_overflow, loadmodule, rootkit, perl

    The model should analyze connection characteristics like duration, protocol,
    service, flags, byte counts, error rates, and suspicious indicators to make
    an informed classification decision.
    """

    network_record: str = dspy.InputField(
        desc=(
            "Structured description of a network connection with features including: "
            "duration, protocol (tcp/udp/icmp), service (http/ftp/smtp/etc), "
            "connection flag (SF/S0/REJ/etc), bytes sent/received, "
            "land attack indicator, wrong fragments, urgent packets, "
            "hot indicators, failed logins, logged in status, "
            "compromised conditions, root shell, su attempted, root access count, "
            "file creations, shells spawned, connection counts, "
            "error rates (SYN/REJ), and service rate statistics"
        )
    )

    attack_type: AttackType = dspy.OutputField(
        desc=(
            "Classification of the network traffic into exactly one category: "
            "'normal' (legitimate traffic), "
            "'dos' (denial of service attack), "
            "'probe' (scanning/reconnaissance), "
            "'r2l' (remote to local unauthorized access), or "
            "'u2r' (user to root privilege escalation). "
            "Output ONLY the category name, nothing else."
        )
    )


class KDDClassificationWithReasoningSignature(dspy.Signature):
    """Extended signature that includes step-by-step reasoning.

    This signature is used for Chain-of-Thought prompting, where the model
    first explains its reasoning before making a classification. This often
    improves accuracy by forcing the model to analyze evidence systematically.

    The reasoning field is automatically populated by DSPy when using
    ChainOfThought module.
    """

    network_record: str = dspy.InputField(
        desc=(
            "Structured description of a network connection with features including: "
            "duration, protocol, service, connection flags, byte counts, "
            "security indicators (failed logins, root access, compromised conditions), "
            "and statistical patterns (error rates, service rates)"
        )
    )

    reasoning: str = dspy.OutputField(
        desc=(
            "Step-by-step analysis of the network connection. Consider: "
            "1) What are the key suspicious indicators? "
            "2) What patterns match known attack types? "
            "3) Are there any anomalies in the connection? "
            "4) What is the most likely classification based on the evidence?"
        )
    )

    attack_type: AttackType = dspy.OutputField(
        desc=(
            "Final classification based on the reasoning above: "
            "'normal', 'dos', 'probe', 'r2l', or 'u2r'"
        )
    )
