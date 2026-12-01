# PySparky Config

An independently installable package for building and composing Spark and
catalog configuration maps. The project will keep its core helpers in the
Python standard library; using them will not require PySpark, create a Spark
session, or contact a cloud service.

The package scaffold and engineering workflow are being established. The
configuration API will be implemented from the independently authored
specification in a separate task. No legacy implementation is copied.

## Development

Use mise for the pinned Python and uv tools and native uv for the environment,
lockfile, checks, and builds:

```sh
mise install python@3.11.18 uv@0.13.10
uv sync --locked
uv run --no-sync pytest
uv run --no-sync ruff check .
uv run --no-sync ruff format --check .
uv run --no-sync mypy src
uv build
uv run --no-sync python scripts/check_license_consistency.py --dist dist
```

The package has no Spark or cloud runtime dependency. Its configuration
helpers return standard Python mappings; callers pass those mappings to their
own Spark or catalog setup.

## License

Original material in this repository is available under the
[MIT License](LICENSE).
