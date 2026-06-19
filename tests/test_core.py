"""Tests for core types and abstractions."""

from __future__ import annotations

import pytest

from datapipe.core import (
    Pipeline,
    StepResult,
    StepStatus,
    Stream,
    stream,
)
from datapipe import operators as op


class TestStepResult:
    def test_ok_when_completed(self):
        result = StepResult(status=StepStatus.COMPLETED, data=42)
        assert result.ok

    def test_not_ok_when_failed(self):
        result = StepResult(status=StepStatus.FAILED, error=ValueError("boom"))
        assert not result.ok
        assert isinstance(result.error, ValueError)

    def test_not_ok_when_pending(self):
        result = StepResult(status=StepStatus.PENDING)
        assert not result.ok


class TestPipeline:
    def test_create_empty_pipeline(self):
        p = Pipeline()
        assert p.name == "pipeline"
        assert len(p._steps) == 0

    def test_add_step(self, pipeline):
        pipeline.add(object())  # type: ignore[arg-type]
        assert len(pipeline._steps) == 1

    def test_run_with_steps(self):
        executed: list[str] = []

        p = Pipeline()

        @p.step
        def step_one(data):
            executed.append("one")
            return data

        @p.step
        def step_two(data):
            executed.append("two")
            return data

        result = p.run(initial_input={"key": "value"})
        assert result.ok
        assert executed == ["one", "two"]

    def test_run_hooks(self):
        events: list[str] = []

        p = Pipeline()

        @p.on("before_run")
        def before(pipe):
            events.append("before")

        @p.on("after_run")
        def after(pipe, result):
            events.append("after")

        result = p.run()
        assert result.ok
        assert events == ["before", "after"]


class TestStream:
    def test_stream_collect(self, numbers):
        s = stream(numbers)
        assert s.collect() == numbers

    def test_stream_map(self, numbers):
        result = stream(numbers) >> op.map(lambda x: x * 2) >> op.collect()
        assert result == [2, 4, 6, 8, 10, 12, 14, 16, 18, 20]

    def test_stream_filter(self, numbers):
        result = stream(numbers) >> op.filter(lambda x: x % 2 == 0) >> op.collect()
        assert result == [2, 4, 6, 8, 10]

    def test_stream_batch(self, numbers):
        result = stream(numbers) >> op.batch(3) >> op.collect()
        assert result == [[1, 2, 3], [4, 5, 6], [7, 8, 9], [10]]

    def test_stream_flat_map(self):
        result = (
            stream([[1, 2], [3, 4], []])
            >> op.flat_map(lambda x: x)
            >> op.collect()
        )
        assert result == [1, 2, 3, 4]

    def test_stream_reduce(self, numbers):
        result = stream(numbers) >> op.reduce(lambda a, b: a + b, 0) >> op.collect()
        assert result == [55]

    def test_stream_group_by(self):
        items = [
            {"name": "alice", "dept": "eng"},
            {"name": "bob", "dept": "sales"},
            {"name": "carol", "dept": "eng"},
        ]
        result = stream(items) >> op.group_by(lambda x: x["dept"]) >> op.collect()
        groups = dict(result[0])
        assert len(groups["eng"]) == 2
        assert len(groups["sales"]) == 1

    def test_stream_window(self, numbers):
        result = stream(numbers) >> op.window(3) >> op.collect()
        assert result == [
            [1, 2, 3],
            [2, 3, 4],
            [3, 4, 5],
            [4, 5, 6],
            [5, 6, 7],
            [6, 7, 8],
            [7, 8, 9],
            [8, 9, 10],
        ]

    def test_stream_take(self, numbers):
        result = stream(numbers) >> op.take(3) >> op.collect()
        assert result == [1, 2, 3]

    def test_stream_skip(self, numbers):
        result = stream(numbers) >> op.skip(7) >> op.collect()
        assert result == [8, 9, 10]

    def test_stream_distinct(self):
        result = stream([1, 2, 2, 3, 1, 4]) >> op.distinct() >> op.collect()
        assert result == [1, 2, 3, 4]
