"""Pytest fixtures for KDD classifier tests.

This module provides reusable fixtures for testing all components
of the classifier project.
"""

import pandas as pd
import pytest

import dspy
from kdd_classifier.config import settings


@pytest.fixture(scope="session")
def mock_dspy_lm():
    """Configure a mock DSPy language model for testing.

    This fixture sets up a mock LM that returns predictable outputs
    without requiring Ollama to be running.
    """

    class MockLM:
        """Mock language model that returns predictable outputs."""

        def __init__(self):
            self.kwargs = {"temperature": 0.0}
            self.history = []

        def __call__(self, prompt, **kwargs):
            """Mock LM call that returns a fake prediction."""
            # Store prompt for inspection
            self.history.append({"prompt": prompt, "kwargs": kwargs})

            # Return a mock completion
            # In real tests, you might want to parse the prompt and return
            # appropriate mock responses based on content
            return ["normal"]

    mock_lm = MockLM()
    dspy.settings.configure(lm=mock_lm)

    yield mock_lm

    # Cleanup: restore to default (though tests should be isolated)
    dspy.settings.configure(lm=None)


@pytest.fixture
def sample_network_record() -> str:
    """Provide a sample network record for testing classifiers."""
    return """Network Connection:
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
- Different service rate: 0.00"""


@pytest.fixture
def sample_test_dataframe() -> pd.DataFrame:
    """Provide a small test DataFrame with balanced samples."""
    data = {
        "duration": [0, 0, 1, 0, 0],
        "protocol_type": ["tcp", "tcp", "tcp", "tcp", "tcp"],
        "service": ["http", "private", "private", "ftp", "telnet"],
        "flag": ["SF", "REJ", "S0", "SF", "SF"],
        "src_bytes": [215, 0, 0, 5, 1196],
        "dst_bytes": [45076, 0, 0, 464, 1184],
        "land": [0, 0, 0, 0, 0],
        "wrong_fragment": [0, 0, 0, 0, 0],
        "urgent": [0, 0, 0, 0, 0],
        "hot": [0, 0, 0, 0, 0],
        "num_failed_logins": [0, 0, 0, 3, 0],
        "logged_in": [1, 0, 0, 0, 1],
        "num_compromised": [0, 0, 0, 0, 3],
        "root_shell": [0, 0, 0, 0, 1],
        "su_attempted": [0, 0, 0, 0, 1],
        "num_root": [0, 0, 0, 0, 2],
        "num_file_creations": [0, 0, 0, 0, 0],
        "num_shells": [0, 0, 0, 0, 0],
        "num_access_files": [0, 0, 0, 0, 0],
        "num_outbound_cmds": [0, 0, 0, 0, 0],
        "is_host_login": [0, 0, 0, 0, 0],
        "is_guest_login": [0, 0, 0, 0, 0],
        "count": [1, 255, 30, 1, 1],
        "srv_count": [1, 254, 10, 1, 1],
        "serror_rate": [0.0, 1.0, 1.0, 0.0, 0.0],
        "srv_serror_rate": [0.0, 0.01, 0.06, 0.0, 0.0],
        "rerror_rate": [0.0, 0.0, 0.0, 1.0, 0.0],
        "srv_rerror_rate": [0.0, 0.0, 0.0, 1.0, 0.0],
        "same_srv_rate": [1.0, 1.0, 0.03, 1.0, 1.0],
        "diff_srv_rate": [0.0, 0.0, 0.97, 0.0, 0.0],
        "srv_diff_host_rate": [0.0, 0.0, 0.04, 0.0, 0.0],
        "dst_host_count": [0, 255, 255, 0, 0],
        "dst_host_srv_count": [0, 254, 10, 0, 0],
        "dst_host_same_srv_rate": [0.0, 1.0, 0.04, 0.0, 0.0],
        "dst_host_diff_srv_rate": [0.0, 0.01, 0.06, 0.0, 0.0],
        "dst_host_same_src_port_rate": [0.0, 0.0, 0.0, 0.0, 0.0],
        "dst_host_srv_diff_host_rate": [0.0, 0.0, 0.0, 0.0, 0.0],
        "dst_host_serror_rate": [0.0, 0.0, 1.0, 0.0, 0.0],
        "dst_host_srv_serror_rate": [0.0, 0.0, 1.0, 0.0, 0.0],
        "dst_host_rerror_rate": [0.0, 0.0, 0.0, 0.0, 0.0],
        "dst_host_srv_rerror_rate": [0.0, 0.0, 0.0, 0.0, 0.0],
        "attack_type": ["normal.", "neptune.", "portsweep.", "guess_passwd.", "buffer_overflow."],
        "attack_category": ["normal", "dos", "probe", "r2l", "u2r"],
    }

    return pd.DataFrame(data)


@pytest.fixture
def temp_data_dir(tmp_path):
    """Provide a temporary directory for test data."""
    data_dir = tmp_path / "data"
    data_dir.mkdir()
    return data_dir


@pytest.fixture
def mock_ollama_response():
    """Provide a mock Ollama API response."""

    def _create_response(attack_type: str = "normal", reasoning: str = ""):
        """Create a mock response with specified values."""
        response = {"attack_type": attack_type}
        if reasoning:
            response["reasoning"] = reasoning
        return response

    return _create_response
