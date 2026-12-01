"""Explicit-version Spark configuration presets.

These functions only render string-valued Spark configuration. They do not
resolve artifacts, create a Spark session, or access external services.
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Literal
from urllib.parse import urlsplit

_VERSION = re.compile(r"\d+\.\d+(?:\.\d+)?(?:[-+][A-Za-z0-9.-]+)?\Z")
_SPARK_LINE = re.compile(r"(?P<major>\d+)\.(?P<minor>\d+)\Z")
_CATALOG_NAME = re.compile(r"[A-Za-z_][A-Za-z0-9_]*\Z")
_AWS_REGION = re.compile(r"[a-z0-9]+(?:-[a-z0-9]+)*-\d+\Z")
_SCALA_BINARY_VERSIONS = {"2.12", "2.13"}

_ICEBERG_SPARK = "org.apache.iceberg.spark.SparkCatalog"
_ICEBERG_EXTENSIONS = (
    "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions"
)
_ICEBERG_S3_FILE_IO = "org.apache.iceberg.aws.s3.S3FileIO"


def _required_text(name: str, value: str) -> str:
    if not isinstance(value, str):
        raise TypeError(f"{name} must be a string")
    if not value.strip():
        raise ValueError(f"{name} must not be empty")
    if value != value.strip():
        raise ValueError(f"{name} must not have leading or trailing whitespace")
    return value


def _release_version(name: str, value: str) -> str:
    value = _required_text(name, value)
    if not _VERSION.fullmatch(value) or "SNAPSHOT" in value.upper():
        raise ValueError(f"{name} must be an explicit release version")
    return value


def _spark_scala_versions(spark_version: str, scala_binary_version: str) -> None:
    spark_version = _required_text("spark_version", spark_version)
    scala_binary_version = _required_text("scala_binary_version", scala_binary_version)
    match = _SPARK_LINE.fullmatch(spark_version)
    if match is None:
        raise ValueError("spark_version must be a major.minor line, such as '3.5'")
    if scala_binary_version not in _SCALA_BINARY_VERSIONS:
        raise ValueError("scala_binary_version must be '2.12' or '2.13'")

    major = int(match.group("major"))
    minor = int(match.group("minor"))
    if major not in {3, 4}:
        raise ValueError("only Spark 3.x and 4.x version lines are supported")
    if major == 4 and scala_binary_version != "2.13":
        raise ValueError("Spark 4.x requires Scala binary version 2.13")
    if major == 3 and minor < 2 and scala_binary_version != "2.12":
        raise ValueError("Spark 3.0 and 3.1 support Scala binary version 2.12 only")


def _catalog_name(value: str) -> str:
    value = _required_text("catalog_name", value)
    if not _CATALOG_NAME.fullmatch(value):
        raise ValueError(
            "catalog_name must start with a letter or underscore and contain "
            "only letters, digits, and underscores"
        )
    return value


def _catalog_uri(value: str) -> str:
    value = _required_text("catalog_uri", value)
    parsed = urlsplit(value)
    if parsed.scheme not in {"http", "https"} or not parsed.netloc:
        raise ValueError("catalog_uri must be an absolute http or https URL")
    return value


def _hive_metastore_uri(value: str) -> str:
    value = _required_text("catalog_uri", value)
    parsed = urlsplit(value)
    if parsed.scheme != "thrift" or not parsed.netloc:
        raise ValueError("Hive catalog_uri must be an absolute thrift URL")
    return value


def _aws_region(value: str) -> str:
    value = _required_text("region", value)
    if not _AWS_REGION.fullmatch(value):
        raise ValueError("region must use an AWS region name such as 'us-west-2'")
    return value


def _iceberg_catalog_config(
    *,
    spark_version: str,
    scala_binary_version: str,
    iceberg_version: str,
    catalog_name: str,
    catalog_type: Literal["hadoop", "hive", "rest", "glue"],
    warehouse: str,
    catalog_uri: str | None = None,
    include_aws_bundle: bool = False,
) -> dict[str, str]:
    if catalog_type not in {"hadoop", "hive", "rest", "glue"}:
        raise ValueError("catalog_type must be hadoop, hive, rest, or glue")
    _spark_scala_versions(spark_version, scala_binary_version)
    iceberg_version = _release_version("iceberg_version", iceberg_version)
    catalog_name = _catalog_name(catalog_name)
    warehouse = _required_text("warehouse", warehouse)

    if catalog_type == "rest":
        if catalog_uri is None:
            raise ValueError("catalog_uri is required for a REST catalog")
        catalog_uri = _catalog_uri(catalog_uri)
    elif catalog_type == "hive" and catalog_uri is not None:
        catalog_uri = _hive_metastore_uri(catalog_uri)
    elif catalog_uri is not None:
        raise ValueError("catalog_uri is only used by REST and Hive catalogs")

    packages = [
        (
            "org.apache.iceberg:iceberg-spark-runtime-"
            f"{spark_version}_{scala_binary_version}:{iceberg_version}"
        )
    ]
    if include_aws_bundle:
        packages.append(f"org.apache.iceberg:iceberg-aws-bundle:{iceberg_version}")

    prefix = f"spark.sql.catalog.{catalog_name}"
    config = {
        "spark.jars.packages": ",".join(packages),
        "spark.sql.extensions": _ICEBERG_EXTENSIONS,
        prefix: _ICEBERG_SPARK,
        f"{prefix}.type": catalog_type,
        f"{prefix}.warehouse": warehouse,
    }
    if catalog_uri is not None:
        config[f"{prefix}.uri"] = catalog_uri
    return config


def iceberg_spark_config(
    *,
    spark_version: str,
    scala_binary_version: str,
    iceberg_version: str,
    catalog_name: str,
    catalog_type: Literal["hadoop", "hive", "rest"],
    warehouse: str,
    catalog_uri: str | None = None,
) -> dict[str, str]:
    """Build an Iceberg Hadoop, Hive, or REST catalog configuration map.

    ``spark_version`` is the Spark major/minor line used in Iceberg's runtime
    artifact name. This function does not verify that the selected Iceberg
    release exists or supports the host's complete runtime tuple.
    """
    if catalog_type not in {"hadoop", "hive", "rest"}:
        raise ValueError("catalog_type must be hadoop, hive, or rest")
    return _iceberg_catalog_config(
        spark_version=spark_version,
        scala_binary_version=scala_binary_version,
        iceberg_version=iceberg_version,
        catalog_name=catalog_name,
        catalog_type=catalog_type,
        warehouse=warehouse,
        catalog_uri=catalog_uri,
    )


def aws_glue_spark_config(
    *,
    spark_version: str,
    scala_binary_version: str,
    iceberg_version: str,
    catalog_name: str,
    warehouse: str,
) -> dict[str, str]:
    """Build an Iceberg Glue catalog map using the Iceberg AWS dependency bundle.

    AWS SDK libraries are supplied transitively by the version-matched
    ``iceberg-aws-bundle`` coordinate; this factory does not add a second SDK
    version. Authentication and region selection remain with the caller's AWS
    runtime configuration.
    """
    config = _iceberg_catalog_config(
        spark_version=spark_version,
        scala_binary_version=scala_binary_version,
        iceberg_version=iceberg_version,
        catalog_name=catalog_name,
        catalog_type="glue",
        warehouse=warehouse,
        include_aws_bundle=True,
    )
    config[f"spark.sql.catalog.{_catalog_name(catalog_name)}.io-impl"] = (
        _ICEBERG_S3_FILE_IO
    )
    return config


def aws_glue_rest_spark_config(
    *,
    spark_version: str,
    scala_binary_version: str,
    iceberg_version: str,
    catalog_name: str,
    region: str,
    aws_account_id: str,
) -> dict[str, str]:
    """Build a Spark map for the AWS Glue Iceberg REST endpoint.

    ``aws_account_id`` is emitted as Iceberg's REST warehouse identifier. The
    function neither reads nor creates AWS credentials.
    """
    region = _aws_region(region)
    aws_account_id = _required_text("aws_account_id", aws_account_id)
    config = _iceberg_catalog_config(
        spark_version=spark_version,
        scala_binary_version=scala_binary_version,
        iceberg_version=iceberg_version,
        catalog_name=catalog_name,
        catalog_type="rest",
        warehouse=aws_account_id,
        catalog_uri=f"https://glue.{region}.amazonaws.com/iceberg",
        include_aws_bundle=True,
    )
    prefix = f"spark.sql.catalog.{_catalog_name(catalog_name)}"
    config[f"{prefix}.rest.sigv4-enabled"] = "true"
    config[f"{prefix}.rest.signing-name"] = "glue"
    config[f"{prefix}.rest.signing-region"] = region
    return config


def aws_s3_spark_config(*, hadoop_version: str) -> dict[str, str]:
    """Build a Hadoop S3A config map for a caller-selected Hadoop release.

    Match ``hadoop_version`` to the Hadoop libraries supplied by the Spark
    distribution. Credentials are intentionally outside this preset.
    """
    hadoop_version = _release_version("hadoop_version", hadoop_version)
    return {
        "spark.jars.packages": f"org.apache.hadoop:hadoop-aws:{hadoop_version}",
        "spark.hadoop.fs.s3a.impl": "org.apache.hadoop.fs.s3a.S3AFileSystem",
    }


def aws_s3_tables_spark_config(
    *,
    spark_version: str,
    scala_binary_version: str,
    iceberg_version: str,
    catalog_name: str,
    region: str,
    table_bucket_arn: str,
) -> dict[str, str]:
    """Build an Iceberg REST configuration map for an S3 Tables bucket.

    The Iceberg AWS bundle supplies the matching AWS SDK dependency set. The
    caller supplies a table-bucket ARN and the region; no network or IAM access
    occurs while constructing the map.
    """
    region = _aws_region(region)
    table_bucket_arn = _required_text("table_bucket_arn", table_bucket_arn)
    config = _iceberg_catalog_config(
        spark_version=spark_version,
        scala_binary_version=scala_binary_version,
        iceberg_version=iceberg_version,
        catalog_name=catalog_name,
        catalog_type="rest",
        warehouse=table_bucket_arn,
        catalog_uri=f"https://s3tables.{region}.amazonaws.com/iceberg",
        include_aws_bundle=True,
    )
    prefix = f"spark.sql.catalog.{_catalog_name(catalog_name)}"
    config[f"{prefix}.rest.sigv4-enabled"] = "true"
    config[f"{prefix}.rest.signing-name"] = "s3tables"
    config[f"{prefix}.rest.signing-region"] = region
    config[f"{prefix}.io-impl"] = _ICEBERG_S3_FILE_IO
    config[f"{prefix}.rest-metrics-reporting-enabled"] = "false"
    return config


def mongodb_spark_config(
    *,
    spark_version: str,
    scala_binary_version: str,
    connector_version: str,
) -> dict[str, str]:
    """Build a MongoDB Spark Connector dependency map without connection data.

    Connector release compatibility must be checked against MongoDB's current
    Spark/Scala compatibility table. Connection URIs and credentials are not
    accepted or emitted by this factory.
    """
    _spark_scala_versions(spark_version, scala_binary_version)
    connector_version = _release_version("connector_version", connector_version)
    artifact = f"mongo-spark-connector_{scala_binary_version}"
    return {
        "spark.jars.packages": (f"org.mongodb.spark:{artifact}:{connector_version}")
    }


@dataclass(frozen=True)
class AwsS3SparkConfig:
    """Object-oriented wrapper around :func:`aws_s3_spark_config`."""

    hadoop_version: str

    def to_spark_config_map(self) -> dict[str, str]:
        return aws_s3_spark_config(hadoop_version=self.hadoop_version)


@dataclass(frozen=True)
class AwsS3TablesSparkConfig:
    """Object-oriented wrapper for the S3 Tables Iceberg REST preset."""

    spark_version: str
    scala_binary_version: str
    iceberg_version: str
    catalog_name: str
    region: str
    table_bucket_arn: str

    def to_spark_config_map(self) -> dict[str, str]:
        return aws_s3_tables_spark_config(
            spark_version=self.spark_version,
            scala_binary_version=self.scala_binary_version,
            iceberg_version=self.iceberg_version,
            catalog_name=self.catalog_name,
            region=self.region,
            table_bucket_arn=self.table_bucket_arn,
        )
