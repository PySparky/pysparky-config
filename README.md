# PySparky Config

An independently installable package for building and composing Spark and
catalog configuration maps. Its core helpers use only the Python standard
library; using them does not require PySpark, create a Spark session, or
contact a cloud service.

The package provides explicit-version factories that return plain
`dict[str, str]` values and `compose_spark_configs` for deterministic map
composition. It does not import PySpark, create a Spark session, resolve Maven
artifacts, contact cloud services, or handle credentials.

## Presets

```python
from pysparky_config import aws_s3_tables_spark_config

settings = aws_s3_tables_spark_config(
    spark_version="3.5",
    scala_binary_version="2.12",
    iceberg_version="1.12.0",
    catalog_name="tables",
    region="us-east-1",
    table_bucket_arn=("arn:aws:s3tables:us-east-1:<account-id>:bucket/<bucket-name>"),
)
```

The version and ARN placeholders make this a configuration-generation example;
it does not contact AWS or establish that a runtime is available.

The map contains the Iceberg runtime and AWS bundle Maven coordinates, the
catalog and REST endpoint settings, and SigV4 service properties. Set these
values before Spark starts because `spark.jars.packages` and Iceberg extensions
are startup configuration. The caller provides credentials through its normal
AWS identity setup; no credential values belong in this package.

Other factories are `iceberg_spark_config` for Hadoop, Hive, and REST catalogs,
`aws_glue_spark_config` for the Iceberg Glue catalog,
`aws_glue_rest_spark_config` for the Glue Iceberg REST endpoint,
`aws_s3_spark_config` for Hadoop S3A, and `mongodb_spark_config` for the MongoDB
connector coordinate. `AwsS3SparkConfig` and `AwsS3TablesSparkConfig` provide
small object wrappers around the corresponding pure factories.

Every package or runtime version is an explicit input. The factories validate
version syntax and Spark/Scala binary pairing, then render configuration
strings; they do not check whether a Maven artifact exists or verify a full
Spark, Java, Hadoop, Iceberg, AWS SDK, or connector compatibility matrix.
Match `hadoop-aws` to the Hadoop libraries in the selected Spark distribution;
that Hadoop release supplies the compatible AWS SDK dependency. The Iceberg
AWS bundle likewise pins its AWS SDK dependencies to the Iceberg release.
These presets do not add a second independently versioned AWS SDK. MongoDB
connection URIs and secrets are intentionally not accepted; configure them
separately using your runtime's secret handling.

The [configuration composition guide](docs/config-composition.md) describes
scalar conflicts, explicit overrides, stable list merging, and Maven
coordinate checks.

The [migration guide](docs/migration.md) maps the legacy configuration symbols
to this package and calls out API and behavior changes. This repository has not
published a PyPI release; follow the
[release checklist](docs/release-checklist.md) before advertising a
`pip install` command.

The `Release validation` workflow runs the supported Python checks and license
consistency gate for `v*` tags or manual dispatch. It validates release
artifacts but does not publish them.

See [PROVENANCE.md](PROVENANCE.md) for the official upstream references used
to verify property names and artifact conventions. The composition utility
does not claim that independently selected Spark, Scala, Hadoop, connector, or
catalog versions are compatible.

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
