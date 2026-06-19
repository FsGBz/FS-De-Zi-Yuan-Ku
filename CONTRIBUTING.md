# Contributing to datapipe

Thanks for taking the time to contribute! 🎉

## Getting Started

1. Fork the repository
2. Clone your fork:
   ```bash
   git clone https://github.com/YOUR_USERNAME/datapipe.git
   cd datapipe
   ```
3. Create a virtual environment and install dev dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -e ".[dev]"
   ```
4. Create a branch:
   ```bash
   git checkout -b feat/my-feature
   ```

## Development Workflow

### Running Tests

```bash
pytest                           # Run all tests
pytest tests/test_core.py        # Run a specific test file
pytest -x --pdb                  # Stop on first failure, drop into pdb
pytest --cov=datapipe --cov-report=html  # Coverage report
```

### Code Quality

We use `ruff` for linting and formatting, and `mypy` for type checking:

```bash
ruff check src/ tests/           # Lint
ruff format src/ tests/          # Format
mypy src/                        # Type check
```

### Commit Messages

Follow [Conventional Commits](https://www.conventionalcommits.org/):

```
feat: add group_by operator
fix: resolve batch edge case with empty input
docs: update README installation instructions
test: add coverage for window operator
refactor: extract backend registry to own module
```

## Pull Request Process

1. Ensure tests pass and coverage doesn't decrease
2. Update documentation if you change public APIs
3. Add an entry to `CHANGELOG.md` under `[Unreleased]`
4. Open a PR against the `main` branch

## Code of Conduct

Be respectful, constructive, and assume good faith.

## Questions?

Open a [Discussion](https://github.com/datapipe-dev/datapipe/discussions) or an [Issue](https://github.com/datapipe-dev/datapipe/issues).
