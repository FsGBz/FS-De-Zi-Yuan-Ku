# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.3.1] - 2024-11-15

### Fixed
- `group_by` operator now correctly handles empty streams
- Type stubs for `Pipeline.step` decorator when used with async functions
- Memory leak in `window` operator when step > 1

## [0.3.0] - 2024-10-28

### Added
- `AsyncBackend` for async pipeline execution
- `peek` operator for side-effect inspection
- `distinct` operator for deduplication
- `register_backend` API for custom backends

### Changed
- `MultiprocessingBackend` now automatically partitions input lists
- Pipeline now supports `on("error", ...)` hooks
- Minimum Python version bumped to 3.9

## [0.2.0] - 2024-09-10

### Added
- `MultiprocessingBackend` for parallel execution
- `window` operator with sliding/tumbling support
- `group_by` and `join` operators
- Pipeline hooks (`before_run`, `after_run`)

### Fixed
- `batch` operator edge case with exact chunk sizes
- `flat_map` type inference with nested generators

## [0.1.0] - 2024-08-01

### Added
- Initial release
- `Pipeline` class with DAG-based step resolution
- `Stream` with chainable operator syntax
- Core operators: `map`, `filter`, `flat_map`, `reduce`, `batch`
- `MemoryBackend` for in-process execution
