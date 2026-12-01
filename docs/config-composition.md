# Compose Spark configuration maps

`pysparky_config.compose_spark_configs` combines the string maps returned by
the preset factories or supplied by an application. It runs with the Python
standard library only; it does not import PySpark, create a session, resolve
Maven artifacts, or contact a service.

```python
from pysparky_config import (
    aws_s3_spark_config,
    compose_spark_configs,
    iceberg_spark_config,
)

settings = compose_spark_configs(
    iceberg_spark_config(
        spark_version="3.5",
        scala_binary_version="2.12",
        iceberg_version="1.12.0",
        catalog_name="lake",
        catalog_type="hadoop",
        warehouse="s3a://<warehouse-bucket>/warehouse",
    ),
    aws_s3_spark_config(hadoop_version="3.3.4"),
)
```

The values above are examples, not a compatibility recommendation. The caller
must check the selected Spark, Scala, Hadoop, Iceberg, and connector versions
against its runtime. Composition does not download JARs or prove that Maven
artifacts exist.

## Merge rules

- Inputs must be mappings with string keys and values. The function returns a
  new `dict[str, str]` and does not mutate its inputs.
- Equal values for an ordinary setting are kept once. Different values for the
  same scalar key raise `ValueError` by default.
- Pass `overrides={...}` to explicitly select a final value for an existing
  scalar key. This can resolve a conflict or replace a single supplied value.
  Overrides cannot add unknown keys or replace either list setting.
- Only `spark.jars.packages` and `spark.sql.extensions` are treated as
  comma-separated lists. Entries are trimmed, merged in first-seen order, and
  exact duplicates are removed. An empty list value contributes no entries.
- Package entries must use `group:artifact:version`. Repeated coordinates at
  the same version are deduplicated; different versions of the same
  group/artifact raise `ValueError`.
- Every other key is scalar. For example, a classpath key with comma-separated
  content is not automatically merged.

```python
settings = compose_spark_configs(
    {"spark.master": "local[1]", "spark.sql.extensions": "org.example.First"},
    {"spark.master": "local[2]", "spark.sql.extensions": "org.example.Second"},
    overrides={"spark.master": "local[4]"},
)
```

The result contains `spark.master=local[4]` and both extensions in their input
order. Without the explicit override, the conflicting `spark.master` values
raise an error. The original maps remain unchanged. A conflict message names
the key but does not print either value.

## Limits and testing

The utility validates the merge structure and three-part Maven coordinate
identity. It does not validate Spark property semantics, runtime compatibility,
connector availability, credentials, or service configuration. Use synthetic
maps to test composition without Spark; normal package CI runs the unit tests
and release workflow checks the built wheel and sdist license metadata.
