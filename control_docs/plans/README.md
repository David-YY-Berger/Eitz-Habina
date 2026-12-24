# DevOps plans

This directory contains proposed implementation and learning plans. Presence in a
plan does not mean the infrastructure or behavior exists.

| Plan | Work covered |
|---|---|
| [`01-environments.md`](01-environments.md) | Environment boundaries, release gates and deployment verification |
| [`02-database.md`](02-database.md) | Atlas isolation, credential setup, copy/restore and recovery drills |
| [`03-containers.md`](03-containers.md) | Website and MCP images, plus local Compose labs |
| [`04-cicd.md`](04-cicd.md) | CI/CD, promotion, supply-chain controls and rollback |
| [`05-kubernetes.md`](05-kubernetes.md) | Local Kubernetes and orchestration labs |
| [`06-observability.md`](06-observability.md) | Operational baselines, smoke tests, SLOs and incident exercises |
| [`07-cloud-production.md`](07-cloud-production.md) | AWS/GCP comparisons and infrastructure-as-code labs |

Every real implementation must update the relevant current-state document under
[`../devops/`](../devops/README.md), MCP contracts, and metrics where applicable.
