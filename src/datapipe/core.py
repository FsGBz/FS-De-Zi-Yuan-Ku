"""Core types and abstractions for datapipe."""

from __future__ import annotations

from abc import ABC, abstractmethod
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass, field
from enum import Enum, auto
from typing import Any, Generic, TypeVar

T = TypeVar("T")
U = TypeVar("U")

# ---------------------------------------------------------------------------
# Status
# ---------------------------------------------------------------------------

class StepStatus(Enum):
    PENDING = auto()
    RUNNING = auto()
    COMPLETED = auto()
    FAILED = auto()
    SKIPPED = auto()

# ---------------------------------------------------------------------------
# Result
# ---------------------------------------------------------------------------

@dataclass
class StepResult(Generic[T]):
    status: StepStatus
    data: T | None = None
    error: Exception | None = None
    duration_ms: float = 0.0

    @property
    def ok(self) -> bool:
        return self.status == StepStatus.COMPLETED

# ---------------------------------------------------------------------------
# Step
# ---------------------------------------------------------------------------

class Step(Generic[T, U], ABC):
    """Abstract processing step in a pipeline."""

    name: str = "step"

    @abstractmethod
    def execute(self, input_data: T) -> StepResult[U]:
        ...

    def __rshift__(self, other: Step[U, Any]) -> Pipeline[U, Any]:
        return Pipeline().add(self).add(other)

    def __repr__(self) -> str:
        return f"{type(self).__name__}(name={self.name!r})"


class FunctionStep(Step[T, U]):
    """Step that wraps a plain callable."""

    def __init__(
        self,
        func: Callable[[T], U],
        name: str | None = None,
    ) -> None:
        self._func = func
        self.name = name or getattr(func, "__name__", "lambda")

    def execute(self, input_data: T) -> StepResult[U]:
        try:
            result = self._func(input_data)
            return StepResult(status=StepStatus.COMPLETED, data=result)
        except Exception as exc:
            return StepResult(status=StepStatus.FAILED, error=exc)

# ---------------------------------------------------------------------------
# Stream
# ---------------------------------------------------------------------------

@dataclass
class Stream(Generic[T]):
    """A lazy, composable data stream."""

    _source: Iterable[T]
    _ops: list[Callable[[Iterable[T]], Iterator[Any]]] = field(default_factory=list)

    def __rshift__(self, op: Callable[[Iterable[T]], Iterator[U]]) -> Stream[U]:
        return Stream(self._source, [*self._ops, op])

    def collect(self) -> list[Any]:
        it: Iterator[Any] = iter(self._source)
        for op in self._ops:
            it = op(it)
        return list(it)

    def __iter__(self) -> Iterator[T]:
        return iter(self._source)

# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------

class Pipeline(Generic[T, U]):
    """Directed acyclic graph of processing steps."""

    def __init__(self, name: str = "pipeline") -> None:
        self.name = name
        self._steps: list[Step[Any, Any]] = []
        self._hooks: dict[str, list[Callable[..., Any]]] = {
            "before_run": [],
            "after_run": [],
            "on_error": [],
        }

    def add(self, step: Step[Any, Any]) -> Pipeline[T, U]:
        self._steps.append(step)
        return self

    def step(self, func: Callable[..., Any]) -> Callable[..., Any]:
        wrapped = FunctionStep(func)
        self._steps.append(wrapped)
        return func

    def on(self, event: str, callback: Callable[..., Any]) -> Pipeline[T, U]:
        self._hooks.setdefault(event, []).append(callback)
        return self

    def run(
        self,
        initial_input: Any = None,
        backend: str = "memory",
        **kwargs: Any,
    ) -> StepResult[Any]:
        from datapipe.pipeline import get_backend

        for cb in self._hooks["before_run"]:
            cb(self)

        backend_impl = get_backend(backend, **kwargs)
        result = backend_impl.execute(self._steps, initial_input)

        for cb in self._hooks["after_run"]:
            cb(self, result)

        return result

    async def run_async(self, initial_input: Any = None, **kwargs: Any) -> StepResult[Any]:
        from datapipe.pipeline import AsyncBackend

        backend = AsyncBackend(**kwargs)
        return backend.execute(self._steps, initial_input)

    def __repr__(self) -> str:
        steps = ", ".join(s.name for s in self._steps)
        return f"Pipeline({self.name!r}, steps=[{steps}])"

# ---------------------------------------------------------------------------
# Convenience
# ---------------------------------------------------------------------------

def stream(source: Iterable[T]) -> Stream[T]:
    """Create a new Stream from an iterable source."""
    return Stream(source)
