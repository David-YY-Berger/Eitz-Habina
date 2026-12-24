# DevOps — current state

This directory documents infrastructure and operations that currently exist in the
repository or are verified through configuration. It is not a roadmap.

## Current documentation

| Doc | Covers |
|---|---|
| [`01-environments.md`](01-environments.md) | The `DEPLOYMENT_SETUP` selector and the production/testing Render services |
| [`02-database.md`](02-database.md) | MongoDB targets, logical databases, read/write guards, and backup/copy/restore tooling |
| [`06-observability.md`](06-observability.md) | The public system-monitor dashboard and current Redis audit store |

## Future plans

Implementation and learning plans live in [`../plans/`](../plans/README.md), including:

- environment and release work;
- database isolation and recovery setup;
- local Compose and container validation (image recipes are documented in
  [`../plans/03-containers.md`](../plans/03-containers.md));
- CI/CD and supply-chain automation;
- local Kubernetes;
- operational baselines, smoke tests and incident exercises;
- AWS, GCP and infrastructure-as-code comparisons.

A plan is a proposal unless it is explicitly described as implemented here. Future
provider configuration, paid resources and isolated databases are not authorized by
the presence of a plan document.

See [`../conventions/safety_and_testing.md`](../conventions/safety_and_testing.md)
before any database write or recovery operation.
