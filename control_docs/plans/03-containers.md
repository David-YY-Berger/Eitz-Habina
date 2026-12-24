# Part 3 — Docker and local Compose

[Contents](README.md) · **Prerequisites:** none for image builds; Part 2 for a
fixture-backed database · **Effort:** 4–8 hours · **Cost:** local only

## Current state

The repository has production-oriented image recipes:

- [`Dockerfile.web`](../../Dockerfile.web) runs the Streamlit website.
- [`Dockerfile.mcp`](../../Dockerfile.mcp) runs the standalone ASGI MCP without
  installing Streamlit.

Both use shared dependencies from `requirements-common.txt`. The root
`requirements.txt` adds Streamlit and remains the dependency entrypoint used by
the Render Blueprint. Render still runs native Python services; the Dockerfiles
are not wired to a provider. No Compose file or bundled MongoDB service exists.
The images have not yet been built and verified on a Docker-enabled host.

## Goals

Understand image versus container, build context and `.dockerignore`, port
publishing, health checks, runtime secrets, and data persistence. Measure image
size, cold startup, model download behavior, and memory use; the shared search
stack includes FAISS and Sentence Transformers.

## Labs

1. Audit the build context before building. The Dockerfiles use `COPY . .`;
   `.dockerignore` excludes secrets, backups, environments, and generated files,
   but currently does not exclude `Notes/` or `screenshots/`.
2. From the repository root, build either image:

   ```powershell
   docker build -f Dockerfile.web -t eitz-habina-web .
   docker build -f Dockerfile.mcp -t eitz-habina-mcp .
   ```

3. Run only with an explicitly selected, verified non-production database and
   read-only credentials. Supply secrets at runtime, never as build arguments or
   committed files. Restrict locally published ports to loopback.
4. Verify `/_stcore/health` for the website and `/health` for the MCP, then run
   representative fixture-backed searches. Health endpoints confirm process
   responsiveness, not database permissions or search correctness.
5. Optionally add a local Compose setup with an app, a disposable MongoDB, and a
   named development volume. Inside Compose, use the database service name—not
   `localhost`—in `TEST_DB_URI`. Restrict any published database port to loopback.
6. Test restart behavior, readiness, graceful shutdown, and any volume persistence.
   Remove only lab-owned containers; verify a volume's identity before deleting it.
   Never point destructive exercises at production.

## Done when

The selected image builds, runs against a verified non-production fixture, serves
its health endpoint, and completes representative searches. Secrets are absent
from the image and build context, and the operator can explain what survives a
container restart. If the fixture or Docker host is unavailable, record the lab
as incomplete rather than claiming end-to-end verification.

## Project context

The website uses Streamlit; the MCP is a separate Streamable HTTP service with no
user-facing UI. Both use shared backend search code. MongoDB stores source,
graph, and search-index data; the container images do not contain or back up this
data. Testing selection does not itself prove database isolation. Use verified
read-only database users and consult
[`../conventions/safety_and_testing.md`](../conventions/safety_and_testing.md)
before any database write or recovery operation.
