# Current environments and deployments

## Deployment selector

`DEPLOYMENT_SETUP` is required and validated. It selects database credentials,
public URLs and analytics behavior. The implementation is in
`system_common/DeploymentSetup.py`; missing or invalid values fail instead of
defaulting to production.

| Setup | Website | MCP |
|---|---|---|
| `render_prod` | `https://eitz-habina.onrender.com/` | `https://eitz-habina-prod-mcp.onrender.com/` |
| `render_testing` | `https://eitz-habina-testing.onrender.com/` | `https://eitz-habina-testing-mcp.onrender.com/` |

The root `render.yaml` Blueprint defines all four services. Production and testing
websites run `streamlit_app.py`; production and testing MCP services run
`mcp_render.app:app`. All use native Python processes and the root `requirements.txt`;
the Blueprint does not build Docker images. Optional production-oriented image
recipes are available as [`Dockerfile.web`](../../Dockerfile.web) and
[`Dockerfile.mcp`](../../Dockerfile.mcp), explained in the
[container walkthrough](../plans/03-containers.md). They are not wired to Render
and have not been verified by a local Docker build.

## Configuration boundaries

- Each website and MCP service sets `DEPLOYMENT_SETUP` explicitly.
- Application writes are disabled unless `EITZ_DB_READ_ONLY=false` is set.
- Render readers use `DB_*` variables for production or `TEST_DB_*` for testing.
- Hosted credentials and database URIs are supplied through Render environment
  settings, not committed configuration.
- `BASE_URL` is an operator fallback for tooling; `EITZ_HABINA_BASE_URL` is not read.
- Analytics is on for production unless an explicit admin opt-out is used and is
  always off for testing.
- Railway support, URLs and the former combined Docker/nginx entrypoint have been
  removed. Removing repository support does not stop or delete remote Railway
  services.

## Known verification status

The Render Blueprint, public URL tables and deployment setup validation are checked
into the repository. Actual Render services, credentials, database permissions,
network access and resource fit still require direct provider verification.

The testing deployment currently cannot be described as data-isolated until its
separate MongoDB cluster, credentials and hosted configuration are verified.
See [database current state](02-database.md) and
[environment plan](../plans/01-environments.md).
