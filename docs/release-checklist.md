# Release checklist

This package has no published version yet. The release-validation workflow
checks source and built-artifact consistency; it does not publish to PyPI.

## Before creating a release tag

- [ ] Confirm the intended `pysparky-config` project is controlled by the
  PySparky PyPI organization and that authorized publishing access is available.
- [ ] Confirm an existing trusted publisher is configured for the intended
  GitHub repository and workflow. Do not add secrets, tokens, or publisher
  permissions without the required owner authorization.
- [ ] Check current PyPI project state and verify that the next version is not
  already published or used by an existing tag.
- [ ] Review the release commit, changelog/release notes, public API, migration
  guide, compatibility statements, and third-party notices.
- [ ] Run `uv sync --locked`, `uv run --no-sync pytest`,
  `uv run --no-sync ruff check .`,
  `uv run --no-sync ruff format --check .`,
  `uv run --no-sync mypy src`, and `uv lock --check` on the supported Python
  versions.
- [ ] Run `uv build` and
  `uv run --no-sync python scripts/check_license_consistency.py --dist dist`.
  Confirm both wheel and sdist contain the MIT license and declare
  `License-Expression: MIT`.
- [ ] Confirm GitHub's `Release validation` workflow passes on the exact commit.
  A tag triggers validation only; it does not publish a package.

## Publishing and post-release verification

After the ownership and publisher gates above are satisfied, publish only the
reviewed version from the verified commit through the authorized PyPI
publishing path. Do not create a placeholder release or publish to reserve the
name.

- [ ] Verify the PyPI project page, version, metadata, files, and provenance
  after publication.
- [ ] Install the published wheel in a clean environment and run an API smoke
  check without adding PySpark or cloud SDKs as package dependencies.
- [ ] Record the Git commit, tag, workflow run, artifact hashes, PyPI URL, and
  tested Python/runtime tuple in the private workspace state.
- [ ] Update the README and migration guide to link the actual release.

If a published artifact is defective, prepare a corrective version and direct
users to the last known good release. Do not delete tags, rewrite history, or
yank a release as an automatic rollback.
