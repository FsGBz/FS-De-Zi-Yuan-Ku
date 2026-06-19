"""Backend implementations for pipeline execution."""

from __future__ import annotations

import multiprocessing
import time
from abc import ABC, abstractmethod
from collections.abc import Callable
from concurrent.futures import ProcessPoolExecutor
from typing import Any

from datapipe.core import Step, StepResult, StepStatus


class ExecutionBackend(ABC):
    """Abstract execution backend."""

    @abstractmethod
    def execute(
        self,
        steps: list[Step[Any, Any]],
        initial_input: Any,
    ) -> StepResult[Any]:
        ...


class MemoryBackend(ExecutionBackend):
    """Execute steps sequentially in-process."""

    def execute(
        self,
        steps: list[Step[Any, Any]],
        initial_input: Any,
    ) -> StepResult[Any]:
        current = initial_input
        last_result: StepResult[Any] = StepResult(status=StepStatus.COMPLETED)

        for step in steps:
            t0 = time.perf_counter()
            try:
                result = step.execute(current)
                elapsed = (time.perf_counter() - t0) * 1000
                result.duration_ms = elapsed

                if not result.ok:
                    return result

                current = result.data
                last_result = result
            except Exception as exc:
                return StepResult(
                    status=StepStatus.FAILED,
                    error=exc,
                    duration_ms=(time.perf_counter() - t0) * 1000,
                )

        return last_result


class MultiprocessingBackend(ExecutionBackend):
    """Execute steps using a process pool for data-parallel steps."""

    def __init__(self, workers: int = 4) -> None:
        self.workers = workers

    def execute(
        self,
        steps: list[Step[Any, Any]],
        initial_input: Any,
    ) -> StepResult[Any]:
        if not steps:
            return StepResult(status=StepStatus.COMPLETED)

        current = initial_input

        with ProcessPoolExecutor(max_workers=self.workers) as pool:
            for step in steps:
                t0 = time.perf_counter()

                # For parallel steps, partition and farm out
                if isinstance(current, list) and len(current) > self.workers:
                    chunk_size = max(1, len(current) // self.workers)
                    chunks = [
                        current[i : i + chunk_size]
                        for i in range(0, len(current), chunk_size)
                    ]
                    futures = [pool.submit(step.execute, c) for c in chunks]
                    results = [f.result() for f in futures]

                    failures = [r for r in results if not r.ok]
                    if failures:
                        return failures[0]

                    current = []
                    for r in results:
                        if r.data is not None:
                            if isinstance(r.data, list):
                                current.extend(r.data)
                            else:
                                current.append(r.data)
                else:
                    result = step.execute(current)
                    elapsed = (time.perf_counter() - t0) * 1000
                    result.duration_ms = elapsed
                    if not result.ok:
                        return result
                    current = result.data

        return StepResult(
            status=StepStatus.COMPLETED,
            data=current,
            duration_ms=0.0,
        )


class AsyncBackend(ExecutionBackend):
    """Execute steps asynchronously."""

    async def execute(  # type: ignore[override]
        self,
        steps: list[Step[Any, Any]],
        initial_input: Any,
    ) -> StepResult[Any]:
        import asyncio

        current = initial_input
        last_result: StepResult[Any] = StepResult(status=StepStatus.COMPLETED)

        for step in steps:
            t0 = time.perf_counter()
            try:
                # Execute in thread pool to avoid blocking the event loop
                result = await asyncio.to_thread(step.execute, current)
                elapsed = (time.perf_counter() - t0) * 1000
                result.duration_ms = elapsed

                if not result.ok:
                    return result

                current = result.data
                last_result = result
            except Exception as exc:
                return StepResult(
                    status=StepStatus.FAILED,
                    error=exc,
                    duration_ms=(time.perf_counter() - t0) * 1000,
                )

        return last_result


# ---------------------------------------------------------------------------
# Backend registry
# ---------------------------------------------------------------------------

_BACKENDS: dict[str, type[ExecutionBackend]] = {
    "memory": MemoryBackend,
    "multiprocessing": MultiprocessingBackend,
    "asyncio": AsyncBackend,
}


def get_backend(name: str, **kwargs: Any) -> ExecutionBackend:
    """Look up and instantiate a backend by name."""
    cls = _BACKENDS.get(name)
    if cls is None:
        raise ValueError(
            f"Unknown backend: {name!r}. Available: {list(_BACKENDS)}"
        )
    return cls(**kwargs)


def register_backend(name: str, cls: type[ExecutionBackend]) -> None:
    """Register a custom execution backend."""
    _BACKENDS[name] = cls
