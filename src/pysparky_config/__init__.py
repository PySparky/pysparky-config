"""Standard-library helpers for composing Spark configuration mappings."""

from pysparky_config.composition import compose_spark_configs
from pysparky_config.presets import (
    AwsS3SparkConfig,
    AwsS3TablesSparkConfig,
    aws_glue_rest_spark_config,
    aws_glue_spark_config,
    aws_s3_spark_config,
    aws_s3_tables_spark_config,
    iceberg_spark_config,
    mongodb_spark_config,
)

__all__ = (
    "AwsS3SparkConfig",
    "AwsS3TablesSparkConfig",
    "aws_glue_rest_spark_config",
    "aws_glue_spark_config",
    "aws_s3_spark_config",
    "aws_s3_tables_spark_config",
    "compose_spark_configs",
    "iceberg_spark_config",
    "mongodb_spark_config",
)
