"""Check MIT declarations in source, wheel, and source distribution."""

from __future__ import annotations

import argparse
import tarfile
import zipfile
from email.parser import Parser
from pathlib import Path, PurePosixPath

import tomllib


def fail(message: str) -> None:
    raise SystemExit(f"License consistency check failed: {message}")


def normalize(text: str) -> str:
    return text.replace("\r\n", "\n").strip()


def check_metadata(text: str, artifact: str) -> None:
    metadata = Parser().parsestr(text)
    if metadata.get("License-Expression") != "MIT":
        fail(f"{artifact} must declare License-Expression: MIT")
    if not any(
        PurePosixPath(name).name.upper() == "LICENSE"
        for name in metadata.get_all("License-File", [])
    ):
        fail(f"{artifact} must declare LICENSE in License-File metadata")


def check_source(root: Path) -> str:
    license_path = root / "LICENSE"
    if not license_path.is_file():
        fail("LICENSE is missing")
    license_text = license_path.read_text(encoding="utf-8")
    for marker in (
        "MIT License",
        "Permission is hereby granted, free of charge",
        'THE SOFTWARE IS PROVIDED "AS IS"',
    ):
        if marker not in license_text:
            fail(f"LICENSE is missing MIT text marker {marker!r}")

    readme = (root / "README.md").read_text(encoding="utf-8")
    if "MIT License" not in readme or "[MIT License](LICENSE)" not in readme:
        fail("README.md must link to and identify the MIT License")

    with (root / "pyproject.toml").open("rb") as file:
        project = tomllib.load(file).get("project", {})
    if project.get("license") != "MIT":
        fail("pyproject.toml must declare project.license = 'MIT'")
    if "LICENSE" not in project.get("license-files", []):
        fail("pyproject.toml must include LICENSE in project.license-files")
    if project.get("dependencies") != []:
        fail("pysparky-config must not declare mandatory runtime dependencies")

    provenance = (root / "PROVENANCE.md").read_text(encoding="utf-8")
    for marker in (
        "CC0-1.0",
        "does not override the LICENSE",
        "No prior CC0 grant is changed or restricted",
        "No source code, tests, notebook cells,",
    ):
        if marker not in provenance:
            fail(f"PROVENANCE.md is missing {marker!r}")

    notices = (root / "THIRD-PARTY-NOTICES.md").read_text(encoding="utf-8")
    if "no third-party source code" not in notices.lower():
        fail("THIRD-PARTY-NOTICES.md must describe the initial material inventory")
    if "There are no runtime dependencies." not in notices:
        fail("THIRD-PARTY-NOTICES.md must state the runtime dependency policy")

    for workflow_name in ("package.yml", "release-validation.yml"):
        workflow_path = root / ".github" / "workflows" / workflow_name
        if not workflow_path.is_file():
            fail(f".github/workflows/{workflow_name} is missing")
        workflow = workflow_path.read_text(encoding="utf-8")
        if "license_check_script: scripts/check_license_consistency.py" not in workflow:
            fail(f"{workflow_name} must run the license check on release validation")

    return normalize(license_text)


def check_wheel(path: Path, license_text: str) -> None:
    with zipfile.ZipFile(path) as wheel:
        names = wheel.namelist()
        metadata_names = [
            name for name in names if name.endswith(".dist-info/METADATA")
        ]
        if len(metadata_names) != 1:
            fail(f"{path.name} must contain exactly one METADATA file")
        metadata_text = wheel.read(metadata_names[0]).decode("utf-8")
        check_metadata(metadata_text, path.name)
        if "Requires-Dist:" in metadata_text:
            fail(f"{path.name} must not declare runtime dependencies")

        license_names = [
            name for name in names if PurePosixPath(name).name.upper() == "LICENSE"
        ]
        if not license_names:
            fail(f"{path.name} does not include LICENSE")
        if not any(
            normalize(wheel.read(name).decode("utf-8")) == license_text
            for name in license_names
        ):
            fail(f"{path.name} LICENSE differs from source LICENSE")


def check_sdist(path: Path, license_text: str) -> None:
    with tarfile.open(path, mode="r:gz") as source:
        members = source.getmembers()
        metadata_members = [
            member for member in members if member.name.endswith("/PKG-INFO")
        ]
        if len(metadata_members) != 1:
            fail(f"{path.name} must contain exactly one PKG-INFO file")
        metadata_file = source.extractfile(metadata_members[0])
        if metadata_file is None:
            fail(f"{path.name} PKG-INFO is not a regular file")
        metadata_text = metadata_file.read().decode("utf-8")
        check_metadata(metadata_text, path.name)
        if "Requires-Dist:" in metadata_text:
            fail(f"{path.name} must not declare runtime dependencies")

        license_members = [
            member
            for member in members
            if member.isfile() and PurePosixPath(member.name).name.upper() == "LICENSE"
        ]
        if not license_members:
            fail(f"{path.name} does not include LICENSE")
        license_file = source.extractfile(license_members[0])
        if (
            license_file is None
            or normalize(license_file.read().decode("utf-8")) != license_text
        ):
            fail(f"{path.name} LICENSE differs from source LICENSE")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--dist",
        type=Path,
        required=True,
        help="directory containing uv build artifacts",
    )
    args = parser.parse_args()
    license_text = check_source(Path.cwd())

    wheels = sorted(args.dist.glob("*.whl"))
    sdists = sorted(args.dist.glob("*.tar.gz"))
    if not wheels:
        fail(f"no wheel found in {args.dist}")
    if not sdists:
        fail(f"no source distribution found in {args.dist}")

    for wheel in wheels:
        check_wheel(wheel, license_text)
    for sdist in sdists:
        check_sdist(sdist, license_text)

    print(
        f"MIT consistency verified: source, {len(wheels)} wheel(s), "
        f"and {len(sdists)} source distribution(s)."
    )


if __name__ == "__main__":
    main()
