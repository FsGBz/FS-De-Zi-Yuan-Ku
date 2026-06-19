"""Shared fixtures for datapipe tests."""

from __future__ import annotations

import pytest

from datapipe.core import Pipeline, Step, Stream, stream
from datapipe.pipeline import MemoryBackend


@pytest.fixture
def pipeline() -> Pipeline:
    """Return a fresh pipeline."""
    return Pipeline(name="test_pipeline")


@pytest.fixture
def backend() -> MemoryBackend:
    """Return a memory backend."""
    return MemoryBackend()


@pytest.fixture
def numbers() -> list[int]:
    """A simple list of numbers for testing."""
    return [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
