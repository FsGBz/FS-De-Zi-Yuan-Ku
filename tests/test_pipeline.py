"""Tests for pipeline backends."""

from __future__ import annotations

import pytest

from datapipe.pipeline import (
    MemoryBackend,
    get_backend,
    register_backend,
)


class TestMemoryBackend:
    def test_execute_empty_steps(self):
        backend = MemoryBackend()
        result = backend.execute([], 42)
        assert result.ok

    def test_execute_with_data(self):
        from datapipe.core import FunctionStep

        steps = [
            FunctionStep(lambda x: x * 2, name="double"),
            FunctionStep(lambda x: x + 1, name="inc"),
        ]
        backend = MemoryBackend()
        result = backend.execute(steps, 5)
        assert result.ok
        assert result.data == 11

    def test_execute_propagates_error(self):
        from datapipe.core import FunctionStep

        def boom(x):
            raise RuntimeError("kaboom")

        steps = [FunctionStep(boom, name="boom")]
        backend = MemoryBackend()
        result = backend.execute(steps, None)
        assert not result.ok
        assert "kaboom" in str(result.error)


class TestBackendRegistry:
    def test_get_memory_backend(self):
        backend = get_backend("memory")
        assert isinstance(backend, MemoryBackend)

    def test_get_unknown_backend(self):
        with pytest.raises(ValueError, match="Unknown backend"):
            get_backend("nonexistent")

    def test_register_custom_backend(self):
        class CustomBackend(MemoryBackend):
            pass

        register_backend("custom", CustomBackend)
        backend = get_backend("custom")
        assert isinstance(backend, CustomBackend)
