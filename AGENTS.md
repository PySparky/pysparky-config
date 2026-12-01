# Repository instructions — PySparky Config

Read [README.md](README.md), the design notes in `docs/`, and
`PROVENANCE.md` before changing configuration keys, composition rules, or
connector examples.

## Repository purpose and boundaries

This package composes and renders configuration mappings. Keep the runtime
standard-library-only. It does not resolve dependencies, download connectors,
connect to a catalog, validate every upstream compatibility matrix, or embed
credentials.

## Project tracking and recovery

Use the single private organization-level GitHub Project for strategic work
across all PySparky repositories. Keep issues in their owning repositories and
add active strategic work when you have maintainer access. Contributors without
Project access should use issues in the owning repository; board access is not
required to contribute. Do not create another organization, repository, team,
or local Kanban board. Follow the [organization project-tracking policy](https://github.com/PySparky/.github/blob/main/CONTRIBUTING.md#project-tracking-and-recovery).
For substantial work, use a private workspace `TASK.md` checklist; do not
create remote issues for temporary steps.

## Configuration boundaries

- Keep connector and runtime versions explicit inputs. Configuration output
  is not proof that a connector is installed or supported.
- Preserve conflict errors and documented merge rules; do not silently
  overwrite user-supplied scalar values.
- Do not add network, filesystem, cloud, Spark-session, or credential access
  to configuration generation.
- Use the existing locked `uv` and pinned `mise` workflow. Record external
  documentation references without copying upstream text.
