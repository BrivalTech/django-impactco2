# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- Project setup: package structure, tooling (Ruff, mypy, pytest, coverage) and CI workflow.
- `impactco2.__version__`, read from the package metadata.
- `TransportQuery`, `TransportEmission` and `TransportResult` data models, with query validation.
- Package errors: `ImpactCO2Error`, `InvalidQueryError`, `APIUnavailableError`, `APIRejectQueryError`, `UnexpectedResponseError`.
- `ImpactCO2Client` with `transport()`: timeouts, one retry on network or server errors, usable as a context manager.
- Type information (`py.typed`).
