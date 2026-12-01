# Repository provenance and license scope

The initial package layout, module, tests, documentation, metadata, and release
checks were independently authored from the PySparky architecture and
configuration migration specification. No source code, tests, notebook cells,
examples, or documentation were copied or adapted from the legacy core.

The legacy `pysparky-pyspark-helper` repository retains its existing CC0-1.0
LICENSE and history. The configuration implementation originated in commit
`31a90e4085e621c35f6cf48ac5aa596d6ffae26b` (2025-01-16); the core LICENSE at
that revision and today is CC0-1.0. That commit also contains MIT package
metadata, which does not override the LICENSE or establish rights to relicense
the implementation. No prior CC0 grant is changed or restricted.

Original code and documentation in this repository are licensed under MIT.
The package has no third-party runtime dependencies. The workflow calls the
PySparky reusable package workflow at immutable commit
`b4ae890bded57793705ad7f1e514a6e8741912f3`; its actions run externally and are
not vendored here.

## CFG-002 technical references

The version-aware factories were written from the owner-authored handoff
specification and these official technical references. Their property names,
artifact coordinates, and compatibility notes were consulted as facts; no
upstream code, examples, prose, tests, or other copyrightable material was
copied into the package.

- Apache Spark 3.5.8 configuration: <https://spark.apache.org/docs/3.5.8/configuration.html>
- Apache Hadoop S3A dependencies and version alignment: <https://hadoop.apache.org/docs/current/hadoop-aws/tools/hadoop-aws/index.html>
- Apache Hadoop S3A dependency troubleshooting: <https://hadoop.apache.org/docs/current/hadoop-aws/tools/hadoop-aws/troubleshooting_s3a.html>
- Apache Iceberg Spark catalog configuration: <https://iceberg.apache.org/docs/latest/spark-configuration/>
- Apache Iceberg AWS dependencies: <https://iceberg.apache.org/docs/latest/aws/>
- Apache Iceberg 1.12.0 REST signing-region behavior: <https://github.com/apache/iceberg/blob/apache-iceberg-1.12.0/aws/src/main/java/org/apache/iceberg/aws/AwsProperties.java>
- AWS Glue Iceberg REST endpoint: <https://docs.aws.amazon.com/glue/latest/dg/connect-glu-iceberg-rest.html>
- AWS S3 Tables Iceberg REST endpoint: <https://docs.aws.amazon.com/AmazonS3/latest/userguide/s3-tables-integrating-open-source.html>
- MongoDB Spark Connector configuration: <https://www.mongodb.com/docs/spark-connector/current/configuration/>
- MongoDB Spark Connector version compatibility and coordinates: <https://www.mongodb.com/docs/spark-connector/current/getting-started/>

The factories render Maven coordinates but do not resolve them. Upstream
compatibility tables and release availability can change independently; no
runtime bundle is represented as tested unless a later change records the
exact host tuple and verification evidence.

## CFG-003 configuration composition

`pysparky_config.composition.compose_spark_configs`, its synthetic tests, and
the configuration composition guide were independently authored from the
owner-authored rules in `handoff/02-repository-migration.md`. No implementation,
tests, examples, or prose were copied from the legacy core or third-party
projects. The original module and documentation are MIT-licensed under this
repository's existing scope.

Re-audit provenance before incorporating external implementation, tests,
fixtures, examples, documentation, or media. Record exact sources, license
terms, retained notices, and affected files here and in
`THIRD-PARTY-NOTICES.md`.

## CFG-004 migration and release documentation

The migration mapping was independently written from the owner-authored
configuration migration specification and an audit of the legacy module's
public symbol names and behavior. It does not reproduce legacy implementation
or example text. The legacy repository's CC0-1.0 grant and history remain
unchanged; this documentation does not claim a transfer or restriction of
those rights. Release guidance describes the existing validation workflow and
the external PyPI ownership/publisher checks; it does not claim that a package
has been published.

The repository-level `AGENTS.md` was written from PySparky issue #11 and the
owner's one-board decision. It is original project guidance; no third-party
policy text or implementation code was copied, and no license scope changed.
