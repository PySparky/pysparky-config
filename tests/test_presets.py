from __future__ import annotations

import pytest

from pysparky_config import (
    AwsS3SparkConfig,
    AwsS3TablesSparkConfig,
    aws_glue_rest_spark_config,
    aws_glue_spark_config,
    aws_s3_spark_config,
    aws_s3_tables_spark_config,
    iceberg_spark_config,
    mongodb_spark_config,
)


def test_iceberg_hadoop_catalog_uses_explicit_runtime_coordinates() -> None:
    config = iceberg_spark_config(
        spark_version="3.5",
        scala_binary_version="2.12",
        iceberg_version="1.9.1",
        catalog_name="local",
        catalog_type="hadoop",
        warehouse="file:///tmp/warehouse",
    )

    assert config == {
        "spark.jars.packages": (
            "org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.9.1"
        ),
        "spark.sql.extensions": (
            "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions"
        ),
        "spark.sql.catalog.local": "org.apache.iceberg.spark.SparkCatalog",
        "spark.sql.catalog.local.type": "hadoop",
        "spark.sql.catalog.local.warehouse": "file:///tmp/warehouse",
    }
    assert all(
        isinstance(key, str) and isinstance(value, str) for key, value in config.items()
    )


def test_rest_catalog_requires_and_emits_uri() -> None:
    config = iceberg_spark_config(
        spark_version="4.0",
        scala_binary_version="2.13",
        iceberg_version="1.10.0",
        catalog_name="rest_catalog",
        catalog_type="rest",
        catalog_uri="https://catalog.example.test/iceberg",
        warehouse="warehouse-name",
    )

    assert config["spark.sql.catalog.rest_catalog.uri"] == (
        "https://catalog.example.test/iceberg"
    )
    assert "spark.sql.defaultCatalog" not in config


def test_hive_catalog_accepts_thrift_metastore_uri() -> None:
    config = iceberg_spark_config(
        spark_version="3.5",
        scala_binary_version="2.12",
        iceberg_version="1.9.1",
        catalog_name="hive_catalog",
        catalog_type="hive",
        catalog_uri="thrift://metastore.example.test:9083",
        warehouse="s3://<warehouse-bucket>/warehouse",
    )

    assert config["spark.sql.catalog.hive_catalog.uri"] == (
        "thrift://metastore.example.test:9083"
    )


def test_hive_catalog_rejects_non_thrift_metastore_uri() -> None:
    with pytest.raises(ValueError, match="thrift URL"):
        iceberg_spark_config(
            spark_version="3.5",
            scala_binary_version="2.12",
            iceberg_version="1.9.1",
            catalog_name="hive_catalog",
            catalog_type="hive",
            catalog_uri="https://metastore.example.test",
            warehouse="warehouse",
        )


@pytest.mark.parametrize(
    ("spark_version", "scala_binary_version"),
    [("4.0", "2.12"), ("3.1", "2.13"), ("3.5.8", "2.12")],
)
def test_rejects_invalid_or_incompatible_spark_scala_lines(
    spark_version: str, scala_binary_version: str
) -> None:
    with pytest.raises(ValueError):
        mongodb_spark_config(
            spark_version=spark_version,
            scala_binary_version=scala_binary_version,
            connector_version="10.7.0",
        )


def test_iceberg_rejects_missing_rest_uri_and_invalid_catalog_name() -> None:
    with pytest.raises(ValueError, match="catalog_uri is required"):
        iceberg_spark_config(
            spark_version="3.5",
            scala_binary_version="2.12",
            iceberg_version="1.9.1",
            catalog_name="catalog",
            catalog_type="rest",
            warehouse="warehouse",
        )

    with pytest.raises(ValueError, match="catalog_type"):
        iceberg_spark_config(
            spark_version="3.5",
            scala_binary_version="2.12",
            iceberg_version="1.9.1",
            catalog_name="catalog",
            catalog_type="glue",  # type: ignore[arg-type]
            warehouse="warehouse",
        )

    with pytest.raises(ValueError, match="catalog_name"):
        iceberg_spark_config(
            spark_version="3.5",
            scala_binary_version="2.12",
            iceberg_version="1.9.1",
            catalog_name="bad.name",
            catalog_type="hadoop",
            warehouse="warehouse",
        )


def test_iceberg_requires_concrete_release_versions() -> None:
    with pytest.raises(ValueError, match="explicit release version"):
        iceberg_spark_config(
            spark_version="3.5",
            scala_binary_version="2.12",
            iceberg_version="latest",
            catalog_name="catalog",
            catalog_type="hadoop",
            warehouse="warehouse",
        )


def test_aws_glue_catalog_uses_matching_iceberg_aws_bundle() -> None:
    config = aws_glue_spark_config(
        spark_version="3.5",
        scala_binary_version="2.12",
        iceberg_version="1.12.0",
        catalog_name="glue_catalog",
        warehouse="s3://<warehouse-bucket>/warehouse",
    )

    assert config["spark.jars.packages"] == (
        "org.apache.iceberg:iceberg-spark-runtime-3.5_2.12:1.12.0,"
        "org.apache.iceberg:iceberg-aws-bundle:1.12.0"
    )
    assert config["spark.sql.catalog.glue_catalog.type"] == "glue"
    assert config["spark.sql.catalog.glue_catalog.io-impl"] == (
        "org.apache.iceberg.aws.s3.S3FileIO"
    )


def test_aws_glue_rest_uses_region_and_caller_account_identifier() -> None:
    config = aws_glue_rest_spark_config(
        spark_version="3.5",
        scala_binary_version="2.12",
        iceberg_version="1.12.0",
        catalog_name="glue_rest",
        region="us-west-2",
        aws_account_id="<aws-account-id>",
    )

    assert config["spark.sql.catalog.glue_rest.uri"] == (
        "https://glue.us-west-2.amazonaws.com/iceberg"
    )
    assert config["spark.sql.catalog.glue_rest.warehouse"] == "<aws-account-id>"
    assert config["spark.sql.catalog.glue_rest.rest.sigv4-enabled"] == "true"
    assert config["spark.sql.catalog.glue_rest.rest.signing-name"] == "glue"
    assert config["spark.sql.catalog.glue_rest.rest.signing-region"] == "us-west-2"
    assert "AWS_ACCESS_KEY_ID" not in config.values()

    with pytest.raises(ValueError, match="AWS region"):
        aws_glue_rest_spark_config(
            spark_version="3.5",
            scala_binary_version="2.12",
            iceberg_version="1.12.0",
            catalog_name="glue_rest",
            region="not a region",
            aws_account_id="<aws-account-id>",
        )


def test_s3_tables_uses_rest_endpoint_and_bucket_arn_input() -> None:
    config = aws_s3_tables_spark_config(
        spark_version="3.5",
        scala_binary_version="2.12",
        iceberg_version="1.12.0",
        catalog_name="tables",
        region="eu-west-1",
        table_bucket_arn="<table-bucket-arn>",
    )

    assert config["spark.sql.catalog.tables.type"] == "rest"
    assert config["spark.sql.catalog.tables.uri"] == (
        "https://s3tables.eu-west-1.amazonaws.com/iceberg"
    )
    assert config["spark.sql.catalog.tables.warehouse"] == "<table-bucket-arn>"
    assert config["spark.sql.catalog.tables.rest.sigv4-enabled"] == "true"
    assert config["spark.sql.catalog.tables.rest.signing-name"] == "s3tables"
    assert config["spark.sql.catalog.tables.rest.signing-region"] == "eu-west-1"
    assert config["spark.sql.catalog.tables.io-impl"] == (
        "org.apache.iceberg.aws.s3.S3FileIO"
    )


def test_s3a_config_pins_hadoop_aws_to_the_supplied_hadoop_version() -> None:
    config = aws_s3_spark_config(hadoop_version="3.3.4")

    assert config == {
        "spark.jars.packages": "org.apache.hadoop:hadoop-aws:3.3.4",
        "spark.hadoop.fs.s3a.impl": "org.apache.hadoop.fs.s3a.S3AFileSystem",
    }


def test_mongodb_config_emits_only_connector_coordinate() -> None:
    config = mongodb_spark_config(
        spark_version="3.5",
        scala_binary_version="2.12",
        connector_version="10.7.0",
    )

    assert config == {
        "spark.jars.packages": ("org.mongodb.spark:mongo-spark-connector_2.12:10.7.0")
    }
    assert not any("connection.uri" in key.lower() for key in config)


def test_s3_config_objects_delegate_to_pure_factories() -> None:
    assert AwsS3SparkConfig(hadoop_version="3.3.4").to_spark_config_map() == (
        aws_s3_spark_config(hadoop_version="3.3.4")
    )
    options = AwsS3TablesSparkConfig(
        spark_version="3.5",
        scala_binary_version="2.12",
        iceberg_version="1.12.0",
        catalog_name="tables",
        region="us-east-1",
        table_bucket_arn="<table-bucket-arn>",
    )
    assert options.to_spark_config_map() == aws_s3_tables_spark_config(
        spark_version="3.5",
        scala_binary_version="2.12",
        iceberg_version="1.12.0",
        catalog_name="tables",
        region="us-east-1",
        table_bucket_arn="<table-bucket-arn>",
    )
