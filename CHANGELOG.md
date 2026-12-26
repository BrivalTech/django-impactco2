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
- `InMemoryCache`: in-memory cache with a time-to-live (24 hours by default) and an injectable clock.
- Caching in `ImpactCO2Client`, enabled by default: a fresh cached result is returned without calling the API.
- Stale results: when the API is unavailable, the last known result is returned instead of an error.
- `from_cache` and `is_stale` flags on `TransportResult`.
- Django template tags (`{% load impactco2 %}`): `impactco2_table`, `impactco2_chart` and `impactco2_source`, accessible and without JavaScript.
- French translation of the template tags.

### Changed

- Django is now a dependency (`django>=5.2`).
