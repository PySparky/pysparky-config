# Configuration migration guide

The legacy configuration module is in `pysparky.spark_configs`. Its original
repository remains under CC0-1.0, including any rights already granted by that
license. This package is a separately authored MIT implementation based on the
owner's migration specification. It does not copy the legacy implementation,
tests, or examples, and it does not provide import shims.

The replacement API builds ordinary `dict[str, str]` values and has no Spark,
AWS, or MongoDB runtime dependency. Pass a returned map to the Spark setup in
your application. The package does not create a `SparkSession`, read
credentials, download Maven artifacts, or perform an action.

## Legacy symbol mapping

| Legacy symbol | Replacement | Migration notes |
| --- | --- | --- |
| `SparkConfigBase` | No base class replacement. Use a factory or `compose_spark_configs` and keep the resulting mapping in application code. | The package has no generic base type. |
| `SparkConfigBase.to_spark_config_map` | `to_spark_config_map` remains available on `AwsS3SparkConfig` and `AwsS3TablesSparkConfig`; otherwise call a factory directly. | These wrappers are specific to their corresponding presets. |
| `SparkConfigBase.get_spark_conf` | Construct `pyspark.SparkConf` in the application if needed. | PySpark is intentionally not a package dependency. The caller owns this integration step. |
| `AwsS3SparkConfig` | `AwsS3SparkConfig(hadoop_version=...)` or `aws_s3_spark_config(hadoop_version=...)` | The old default dependency version is no longer implicit. Select the Hadoop version supplied by the target Spark distribution. The new map also names the S3A filesystem implementation explicitly. |
| `AwsS3TablesSparkConfig` | `AwsS3TablesSparkConfig(spark_version=..., scala_binary_version=..., iceberg_version=..., catalog_name=..., region=..., table_bucket_arn=...)` or `aws_s3_tables_spark_config(...)` | All runtime and catalog inputs are explicit. The new preset uses the Iceberg REST integration for S3 Tables; it is not a drop-in rendering of the legacy catalog implementation or its default dependency bundle. |
| `iceberg_spark_config` | `iceberg_spark_config(...)` | A module-level dictionary became a factory. Supply Spark and Scala versions, Iceberg version, catalog name/type, and warehouse; REST catalogs also require a catalog URI. |
| `aws_athena_spark_config` | Usually `aws_glue_spark_config(...)` for the Iceberg Glue catalog, or `aws_glue_rest_spark_config(...)` for the Glue REST endpoint. | There is no one-to-one replacement for the legacy combined dictionary. Choose the intended catalog and supply explicit runtime, warehouse, and (for REST) region/account values. The new package does not carry forward the old sample account identifier, mixed dependency versions, credential-provider setting, or unrelated timeout values. |
| `aws_s3_spark_config` | `aws_s3_spark_config(hadoop_version=...)` | A module-level dictionary became a factory. Match the Hadoop release to the host Spark distribution. Credentials remain the caller's responsibility. |
| `mongodb_spark_config` | `mongodb_spark_config(spark_version=..., scala_binary_version=..., connector_version=...)` | A module-level dictionary became a factory that emits only the connector coordinate. Set connection URIs through the application's own configuration and secret handling. |
| `catalog_name` | Pass `catalog_name` to `aws_s3_tables_spark_config(...)` or `AwsS3TablesSparkConfig(...)`. | The module-level sample default is not retained; pass a catalog name for each use. |
| `aws_s3_tables_spark_config` | `aws_s3_tables_spark_config(spark_version=..., scala_binary_version=..., iceberg_version=..., catalog_name=..., region=..., table_bucket_arn=...)` | A module-level dictionary became a factory. It creates the Iceberg REST endpoint and signing properties from explicit values; it does not reuse the legacy dependency list or catalog implementation. |

The new API also adds `aws_glue_spark_config`,
`aws_glue_rest_spark_config`, and `compose_spark_configs`. These have no
one-to-one legacy symbol. See the [preset reference in the README](../README.md)
and the [composition guide](config-composition.md).

## Passing a map to Spark

Create the Spark objects in the application, where PySpark is already an
intentional dependency:

```python
from pyspark import SparkConf

from pysparky_config import iceberg_spark_config

settings = iceberg_spark_config(
    spark_version="3.5",
    scala_binary_version="2.12",
    iceberg_version="1.9.1",
    catalog_name="local",
    catalog_type="hadoop",
    warehouse="/tmp/warehouse",
)
spark_conf = SparkConf().setAll(settings.items())
```

This example only constructs configuration. The selected artifacts and full
Spark/Java/Hadoop compatibility must be checked against the runtime you deploy.
For S3 and catalog access, configure identity and secrets through the host
application's normal mechanism; do not place credentials in a shared config
map.

## License and release status

The legacy core's CC0-1.0 license and history remain unchanged. The migration
does not remove or narrow any prior CC0 grant. The new package's original code
and documentation are MIT-licensed; see [LICENSE](../LICENSE) and
[PROVENANCE.md](../PROVENANCE.md).

No PyPI release is available yet. The organization page and package listing
must be checked again before release; the current public check does not
establish project ownership or trusted-publisher access. See the
[release checklist](release-checklist.md).
