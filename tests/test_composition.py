from __future__ import annotations

import pytest

from pysparky_config import compose_spark_configs


def test_merges_designated_lists_in_first_seen_order_and_deduplicates() -> None:
    first = {
        "spark.jars.packages": "org.example:first:1.0, org.example:second:2.0",
        "spark.sql.extensions": "org.example.First, org.example.Second",
        "spark.master": "local[1]",
    }
    second = {
        "spark.sql.extensions": "org.example.Second,org.example.Third",
        "spark.jars.packages": "org.example:first:1.0,org.example:third:3.0",
        "spark.master": "local[1]",
    }

    assert compose_spark_configs(first, second) == {
        "spark.jars.packages": (
            "org.example:first:1.0,org.example:second:2.0,org.example:third:3.0"
        ),
        "spark.sql.extensions": (
            "org.example.First,org.example.Second,org.example.Third"
        ),
        "spark.master": "local[1]",
    }
    assert first["spark.jars.packages"].startswith("org.example:first:1.0, ")
    assert second["spark.sql.extensions"] == "org.example.Second,org.example.Third"


def test_empty_list_setting_does_not_add_a_leading_separator() -> None:
    assert compose_spark_configs(
        {"spark.jars.packages": ""},
        {"spark.jars.packages": "org.example:first:1.0"},
    ) == {"spark.jars.packages": "org.example:first:1.0"}


def test_equal_scalar_settings_are_kept_once() -> None:
    assert compose_spark_configs(
        {"spark.master": "local[1]"}, {"spark.master": "local[1]"}
    ) == {"spark.master": "local[1]"}


def test_conflicting_scalar_requires_explicit_override() -> None:
    with pytest.raises(
        ValueError, match="conflicting scalar values for 'spark.master'"
    ):
        compose_spark_configs(
            {"spark.master": "local[1]"}, {"spark.master": "local[2]"}
        )


def test_explicit_scalar_override_resolves_conflict_and_keeps_key_order() -> None:
    result = compose_spark_configs(
        {"spark.master": "local[1]", "spark.app.name": "example"},
        {"spark.master": "local[2]"},
        overrides={"spark.master": "local[4]"},
    )

    assert list(result) == ["spark.master", "spark.app.name"]
    assert result == {
        "spark.master": "local[4]",
        "spark.app.name": "example",
    }


def test_explicit_override_can_replace_a_single_scalar_value() -> None:
    assert compose_spark_configs(
        {"spark.master": "local[1]"}, overrides={"spark.master": "local[2]"}
    ) == {"spark.master": "local[2]"}


@pytest.mark.parametrize("key", ["spark.jars.packages", "spark.sql.extensions"])
def test_list_settings_cannot_be_replaced_with_scalar_overrides(key: str) -> None:
    with pytest.raises(ValueError, match="cannot replace list setting"):
        compose_spark_configs({key: ""}, overrides={key: "replacement"})


def test_override_must_target_an_existing_scalar_key() -> None:
    with pytest.raises(ValueError, match="not present in any config"):
        compose_spark_configs(
            {"spark.master": "local[1]"}, overrides={"spark.app.name": "x"}
        )


def test_conflicting_versions_for_same_maven_coordinate_are_rejected() -> None:
    with pytest.raises(ValueError, match="conflicting versions for Maven coordinate"):
        compose_spark_configs(
            {"spark.jars.packages": "org.example:connector:1.0"},
            {"spark.jars.packages": "org.example:connector:2.0"},
        )


@pytest.mark.parametrize(
    ("value", "message"),
    [
        ("org.example:connector", "group:artifact:version"),
        ("org.example::1.0", "group:artifact:version"),
        ("org .example:connector:1.0", "group:artifact:version"),
        ("org.example:connector: 1.0", "group:artifact:version"),
        ("org.example:connector:1.0,", "empty list entries"),
    ],
)
def test_malformed_package_coordinates_are_rejected(value: str, message: str) -> None:
    with pytest.raises(ValueError, match=message):
        compose_spark_configs({"spark.jars.packages": value})


def test_only_designated_list_keys_merge() -> None:
    with pytest.raises(ValueError, match="conflicting scalar values"):
        compose_spark_configs(
            {"spark.driver.extraClassPath": "a.jar"},
            {"spark.driver.extraClassPath": "b.jar"},
        )


def test_input_and_override_mappings_must_contain_strings() -> None:
    with pytest.raises(TypeError, match="must be a mapping"):
        compose_spark_configs([{"spark.master": "local[1]"}])  # type: ignore[arg-type]

    with pytest.raises(TypeError, match="must be a string"):
        compose_spark_configs({"spark.master": 1})  # type: ignore[dict-item]

    with pytest.raises(ValueError, match="keys must be non-empty and trimmed"):
        compose_spark_configs({" spark.master": "local[1]"})

    with pytest.raises(TypeError, match="overrides must be a mapping"):
        compose_spark_configs({"spark.master": "local[1]"}, overrides="bad")  # type: ignore[arg-type]


def test_no_inputs_return_an_empty_mapping() -> None:
    assert compose_spark_configs() == {}
