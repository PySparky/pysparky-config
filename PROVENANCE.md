# Repository provenance and license scope

The initial package layout, module, tests, documentation, metadata, and release
checks were independently authored from the PySparky architecture and
configuration migration specification. No source code, tests, notebook cells,
examples, or documentation were copied or adapted from the legacy core.

The legacy `pysparky-pyspark-helper` repository retains its existing CC0-1.0
LICENSE and history. The configuration implementation originated in commit
`31a90e4085e621c35f6cf48ac5aa596d6ffae26b` (2025-01-16); the core LICENSE at
that revision and today is CC0-1.0. That commit also contains MIT package
metadata, which does not override the LICENSE or establish rights to relicense
the implementation. No prior CC0 grant is changed or restricted.

Original code and documentation in this repository are licensed under MIT.
The package has no third-party runtime dependencies. The workflow calls the
PySparky reusable package workflow at immutable commit
`b4ae890bded57793705ad7f1e514a6e8741912f3`; its actions run externally and are
not vendored here.

Re-audit provenance before incorporating external implementation, tests,
fixtures, examples, documentation, or media. Record exact sources, license
terms, retained notices, and affected files here and in
`THIRD-PARTY-NOTICES.md`.
