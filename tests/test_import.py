import subprocess
import sys


def test_base_import_does_not_load_spark_or_cloud_sdks() -> None:
    code = """
import sys
import pysparky_config

for module in ("pyspark", "boto3", "botocore", "pymongo"):
    assert not any(
        name == module or name.startswith(f"{module}.")
        for name in sys.modules
    ), f"{module} loaded while importing pysparky_config"
"""
    result = subprocess.run(
        [sys.executable, "-c", code],
        capture_output=True,
        check=False,
        text=True,
    )

    assert result.returncode == 0, result.stderr
