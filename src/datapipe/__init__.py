"""datapipe — A lightweight, composable data processing pipeline framework."""

from datapipe.core import (
    Pipeline,
    Step,
    StepResult,
    Stream,
    stream,
)
from datapipe.pipeline import (
    ExecutionBackend,
    MemoryBackend,
    MultiprocessingBackend,
    AsyncBackend,
)
from datapipe import operators as op

__version__ = "0.3.1"
__all__ = [
    "Pipeline",
    "Step",
    "StepResult",
    "Stream",
    "stream",
    "ExecutionBackend",
    "MemoryBackend",
    "MultiprocessingBackend",
    "AsyncBackend",
    "op",
]
