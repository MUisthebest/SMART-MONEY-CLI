"""Test configuration + shared fixtures.

pyproject.toml adds `agent-harness` and repo root to pythonpath, so `import
cli_anything_smartmoney` and `import mcp_server` both work in tests.
"""

from __future__ import annotations

import os
from pathlib import Path

import pytest


@pytest.fixture
def tmp_smartmoney_home(monkeypatch, tmp_path):
    """Redirect ~ to a tmp dir so profile_storage / token_storage write there."""
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setattr(Path, "home", classmethod(lambda cls: tmp_path))
    return tmp_path
