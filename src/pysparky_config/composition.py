"""Deterministic composition for string-valued Spark configuration maps."""

from __future__ import annotations

from collections.abc import Mapping

_LIST_KEYS = frozenset({"spark.jars.packages", "spark.sql.extensions"})
_PACKAGE_KEY = "spark.jars.packages"


def _validated_mapping(name: str, values: Mapping[str, str]) -> dict[str, str]:
    if not isinstance(values, Mapping):
        raise TypeError(f"{name} must be a mapping of strings to strings")

    validated: dict[str, str] = {}
    for key, value in values.items():
        if not isinstance(key, str):
            raise TypeError(f"{name} keys must be strings")
        if not key or key != key.strip():
            raise ValueError(f"{name} keys must be non-empty and trimmed")
        if not isinstance(value, str):
            raise TypeError(f"{name}[{key!r}] must be a string")
        validated[key] = value
    return validated


def _list_items(key: str, value: str) -> list[str]:
    if not value.strip():
        return []

    items = [item.strip() for item in value.split(",")]
    if any(not item for item in items):
        raise ValueError(f"{key} must not contain empty list entries")
    return items


def _package_identity(coordinate: str) -> tuple[str, str, str]:
    parts = coordinate.split(":")
    if len(parts) != 3 or any(
        not part or part != part.strip() or any(char.isspace() for char in part)
        for part in parts
    ):
        raise ValueError(
            "spark.jars.packages entries must use group:artifact:version coordinates"
        )
    group, artifact, version = parts
    return group, artifact, version


def compose_spark_configs(
    *configs: Mapping[str, str],
    overrides: Mapping[str, str] | None = None,
) -> dict[str, str]:
    """Compose Spark config maps with explicit scalar conflict handling.

    Equal scalar values are kept once. Different scalar values raise ``ValueError``
    unless the key appears in ``overrides``. ``spark.jars.packages`` and
    ``spark.sql.extensions`` are merged as comma-separated lists in first-seen
    order, with exact duplicate entries removed. Package coordinates that name the
    same group and artifact at different versions raise ``ValueError``.

    The input mappings are not modified. Keys keep their first-seen order; an
    explicit override changes a value without moving its key. The function uses
    only the standard library and does not validate runtime compatibility or
    initialize Spark.

    Raises:
        TypeError: If an input or override is not a string-to-string mapping.
        ValueError: If a scalar conflict is unresolved, a list entry is malformed,
            a package coordinate is incompatible, or an override targets a list
            setting or unknown key.
    """
    merged: dict[str, str] = {}
    seen_items: dict[str, set[str]] = {}
    list_values: dict[str, list[str]] = {}
    package_versions: dict[tuple[str, str], str] = {}
    explicit = (
        _validated_mapping("overrides", overrides) if overrides is not None else {}
    )

    for index, config in enumerate(configs):
        values = _validated_mapping(f"configs[{index}]", config)
        for key, value in values.items():
            if key in _LIST_KEYS:
                items = _list_items(key, value)
                for item in items:
                    if key == _PACKAGE_KEY:
                        group, artifact, version = _package_identity(item)
                        identity = (group, artifact)
                        previous_version = package_versions.get(identity)
                        if previous_version is not None and previous_version != version:
                            raise ValueError(
                                "conflicting versions for Maven coordinate "
                                f"{group}:{artifact}"
                            )
                        package_versions[identity] = version

                    seen = seen_items.setdefault(key, set())
                    if item not in seen:
                        items_for_key = list_values.setdefault(key, [])
                        items_for_key.append(item)
                        merged[key] = ",".join(items_for_key)
                        seen.add(item)
                if key not in merged:
                    merged[key] = ""
                continue

            previous = merged.get(key)
            if previous is None:
                merged[key] = value
            elif previous != value and key not in explicit:
                raise ValueError(
                    f"conflicting scalar values for {key!r}; provide an explicit override"
                )

    for key, value in explicit.items():
        if key in _LIST_KEYS:
            raise ValueError(f"overrides cannot replace list setting {key!r}")
        if key not in merged:
            raise ValueError(f"override key {key!r} is not present in any config")
        merged[key] = value

    return merged
