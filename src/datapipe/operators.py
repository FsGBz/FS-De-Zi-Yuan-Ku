"""Common operators for stream processing."""

from __future__ import annotations

from collections.abc import Callable, Iterable, Iterator
from itertools import islice
from typing import TypeVar

T = TypeVar("T")
U = TypeVar("U")
K = TypeVar("K")


def map(func: Callable[[T], U]) -> Callable[[Iterable[T]], Iterator[U]]:
    """Transform each element via *func*."""
    def _apply(source: Iterable[T]) -> Iterator[U]:
        for item in source:
            yield func(item)
    return _apply


def filter(func: Callable[[T], bool]) -> Callable[[Iterable[T]], Iterator[T]]:
    """Keep elements where *func* returns True."""
    def _apply(source: Iterable[T]) -> Iterator[T]:
        for item in source:
            if func(item):
                yield item
    return _apply


def flat_map(func: Callable[[T], Iterable[U]]) -> Callable[[Iterable[T]], Iterator[U]]:
    """One-to-many transform."""
    def _apply(source: Iterable[T]) -> Iterator[U]:
        for item in source:
            yield from func(item)
    return _apply


def reduce(
    func: Callable[[U, T], U],
    initial: U,
) -> Callable[[Iterable[T]], Iterator[U]]:
    """Aggregate all elements into a single value."""
    def _apply(source: Iterable[T]) -> Iterator[U]:
        acc = initial
        for item in source:
            acc = func(acc, item)
        yield acc
    return _apply


def batch(size: int) -> Callable[[Iterable[T]], Iterator[list[T]]]:
    """Group elements into fixed-size batches."""
    def _apply(source: Iterable[T]) -> Iterator[list[T]]:
        it = iter(source)
        while True:
            chunk = list(islice(it, size))
            if not chunk:
                return
            yield chunk
    return _apply


def group_by(
    key: Callable[[T], K],
) -> Callable[[Iterable[T]], Iterator[tuple[K, list[T]]]]:
    """Group elements by a key function."""
    def _apply(source: Iterable[T]) -> Iterator[tuple[K, list[T]]]:
        groups: dict[K, list[T]] = {}
        for item in source:
            k = key(item)
            groups.setdefault(k, []).append(item)
        yield from groups.items()
    return _apply


def window(
    size: int,
    step: int = 1,
) -> Callable[[Iterable[T]], Iterator[list[T]]]:
    """Sliding window over the stream."""
    def _apply(source: Iterable[T]) -> Iterator[list[T]]:
        buf: list[T] = []
        for item in source:
            buf.append(item)
            if len(buf) > size:
                buf.pop(0)
            if len(buf) == size:
                yield list(buf)
                buf = buf[step:]
    return _apply


def collect() -> Callable[[Iterable[T]], Iterator[list[T]]]:
    """Collect all elements into a single list."""
    def _apply(source: Iterable[T]) -> Iterator[list[T]]:
        yield list(source)
    return _apply


def take(n: int) -> Callable[[Iterable[T]], Iterator[T]]:
    """Take the first *n* elements."""
    def _apply(source: Iterable[T]) -> Iterator[T]:
        for i, item in enumerate(source):
            if i >= n:
                return
            yield item
    return _apply


def skip(n: int) -> Callable[[Iterable[T]], Iterator[T]]:
    """Skip the first *n* elements."""
    def _apply(source: Iterable[T]) -> Iterator[T]:
        for i, item in enumerate(source):
            if i >= n:
                yield item
    return _apply


def distinct() -> Callable[[Iterable[T]], Iterator[T]]:
    """Yield only unique elements (preserves order)."""
    def _apply(source: Iterable[T]) -> Iterator[T]:
        seen: set[int] = set()
        for item in source:
            h = hash(item)
            if h not in seen:
                seen.add(h)
                yield item
    return _apply


def peek(func: Callable[[T], None]) -> Callable[[Iterable[T]], Iterator[T]]:
    """Call *func* on each element without modifying the stream."""
    def _apply(source: Iterable[T]) -> Iterator[T]:
        for item in source:
            func(item)
            yield item
    return _apply
