# 🐍 datapipe

<p align="center">
  <img src="https://img.shields.io/pypi/v/datapipe?color=blue" alt="PyPI">
  <img src="https://img.shields.io/pypi/pyversions/datapipe?color=green" alt="Python">
  <img src="https://img.shields.io/github/license/datapipe-dev/datapipe?color=orange" alt="License">
  <img src="https://img.shields.io/github/actions/workflow/status/datapipe-dev/datapipe/ci.yml?branch=main" alt="CI">
  <img src="https://img.shields.io/codecov/c/github/datapipe-dev/datapipe?color=red" alt="Coverage">
</p>

A lightweight, composable data processing pipeline framework for Python. Build elegant ETL workflows with a declarative, chainable API.

## ✨ Features

- **Chainable API** — compose pipelines with `>>` and `|` operators
- **Lazy Evaluation** — pipelines are built declaratively and executed only when needed
- **Type-Safe** — full mypy support with generics
- **Pluggable Backends** — swap between in-memory, multiprocessing, and async execution
- **Built-in Operators** — `map`, `filter`, `reduce`, `flat_map`, `batch`, `group_by`, `window`, `join` and more

## 📦 Installation

```bash
pip install datapipe
```

For development extras (testing, linting):

```bash
pip install datapipe[dev]
```

## 🚀 Quick Start

```python
from datapipe import Pipeline, op

# Define a pipeline
pipeline = Pipeline()

@pipeline.step
def extract() -> list[int]:
    return list(range(100))

@pipeline.step
def transform(data: list[int]) -> list[int]:
    return [x * 2 for x in data if x % 3 == 0]

@pipeline.step
def load(data: list[int]) -> None:
    print(f"Processed {len(data)} items: {data[:5]}...")

# Run it
pipeline.run()
```

Or use the chainable operator syntax:

```python
from datapipe import stream

result = (
    stream(range(100))
    >> op.filter(lambda x: x % 3 == 0)
    >> op.map(lambda x: x * 2)
    >> op.batch(size=10)
    >> op.collect()
)
```

## 📖 Core Concepts

### Pipeline

A `Pipeline` is a directed acyclic graph (DAG) of processing steps. Steps can depend on other steps, and the framework resolves execution order automatically.

### Operators

| Operator     | Description                          |
|-------------|--------------------------------------|
| `map`       | Transform each element               |
| `filter`    | Keep elements matching predicate     |
| `flat_map`  | One-to-many transform                |
| `reduce`    | Aggregate all elements               |
| `batch`     | Group elements into fixed-size batches|
| `group_by`  | Group by a key function              |
| `window`    | Sliding/tumbling window over stream  |
| `join`      | Join two streams on a key            |

### Backends

```python
# In-memory (default)
pipeline.run(backend="memory")

# Multi-processing
pipeline.run(backend="multiprocessing", workers=4)

# Async
await pipeline.run_async(backend="asyncio")
```

## 🧪 Development

```bash
# Clone the repo
git clone https://github.com/datapipe-dev/datapipe.git
cd datapipe

# Create virtual environment
python -m venv .venv
source .venv/bin/activate  # or `.venv\Scripts\activate` on Windows

# Install dev dependencies
pip install -e .[dev]

# Run tests
pytest

# Lint
ruff check src/ tests/

# Type check
mypy src/
```

## 🤝 Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## 📄 License

MIT © 2024 datapipe contributors
