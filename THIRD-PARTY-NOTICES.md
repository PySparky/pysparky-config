# Third-party notices

The source tree and distributions contain no third-party source code, tests,
documentation, or assets. There are no runtime dependencies. Configuration
strings that name external Spark connectors or catalogs are Maven coordinates,
not bundled software; the corresponding upstream components keep their own
license terms.

The official technical documents listed in `PROVENANCE.md` were consulted to
check configuration keys, artifact naming, and compatibility notes. No text or
code from those documents is redistributed in this repository.

The PySparky reusable workflow at commit
`b4ae890bded57793705ad7f1e514a6e8741912f3` invokes:

- `actions/checkout` at `3d3c42e5aac5ba805825da76410c181273ba90b1`.
- `jdx/mise-action` at `3277a0f272901982804abc53abd93520db809be4`.

These actions execute in GitHub Actions and are not copied into this
repository; their source and license terms remain with their upstream
projects.

Before copying, adapting, or bundling third-party material, record its exact
source and license here, preserve applicable notices, and include required
license text in affected distributions.
