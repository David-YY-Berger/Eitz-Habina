# Eitz Habina MCP

The MCP URL is chosen by the `DEPLOYMENT_SETUP` system variable (see
[Deployment setups](../devops/01-environments.md#deployment-setups)):
`render_prod` -> `https://eitz-habina-prod-mcp.onrender.com/`,
`render_testing` -> `https://eitz-habina-testing-mcp.onrender.com/`. The MCP
setup page shows only the URL for the selected environment, even in admin mode.
The website and separate MCP server for each environment run as Render web services.
No MCP authentication is required.
Support for remote MCP and its setup varies by chat provider. Railway is unsupported;
its deployment code, URLs, and combined Docker/nginx path have been removed.

## Render deployment

The root [`render.yaml`](../../render.yaml) Blueprint defines four Python web services:

| Environment | Website service | Website URL | Website start command | MCP service | MCP URL |
|---|---|---|---|---|---|
| Production | `eitz-habina` | `https://eitz-habina.onrender.com/` | `python -m streamlit run streamlit_app.py --server.address 0.0.0.0 --server.port $PORT` | `eitz-habina-prod-mcp` | `https://eitz-habina-prod-mcp.onrender.com/` |
| Testing | `eitz-habina-testing` | `https://eitz-habina-testing.onrender.com/` | `python -m streamlit run streamlit_app.py --server.address 0.0.0.0 --server.port $PORT` | `eitz-habina-testing-mcp` | `https://eitz-habina-testing-mcp.onrender.com/` |

All four services build with `pip install -r requirements.txt`. Each MCP service
runs `uvicorn mcp_render.app:app --host 0.0.0.0 --port $PORT` and uses
`GET /health` as its Render health check. Website services use `GET /_stcore/health`.
`mcp_render.app` exposes the Streamable HTTP MCP at `/`, validates
`DEPLOYMENT_SETUP`, and forces `EITZ_DB_READ_ONLY=true`. The MCP URL host is also
used by transport host validation; keep service names and `MCP_URLS` in
`system_common/DeploymentSetup.py` aligned.

The MCP is an independent ASGI service, not a Streamlit page or UI. The optional
[`Dockerfile.mcp`](../../Dockerfile.mcp) starts `mcp_render.app:app` with Uvicorn
and uses `requirements-mcp.txt`, which omits Streamlit while retaining the shared
search dependencies. This image recipe does not change the Render Blueprint or
the MCP contract; see the [container walkthrough](../plans/03-containers.md) for
its runtime configuration and verification limits.

To deploy, create a **Blueprint** in Render from this repository and review all four
services before applying it. Set the production website and MCP services' `DB_URI`,
`DB_READ_ONLY_USERNAME`, and `DB_READ_ONLY_PASSWORD` to the production reader
credentials. Set the testing website and MCP services' `TEST_DB_URI`,
`TEST_DB_READ_ONLY_USERNAME`, and `TEST_DB_READ_ONLY_PASSWORD` to the separate
testing reader credentials. The Blueprint marks these values `sync: false`, so
enter them privately in Render; never commit them or send them in chat. Each service
sets the matching `DEPLOYMENT_SETUP` and `EITZ_DB_READ_ONLY=true`. Use only MongoDB users with
`read` access to `Sources`, `Graphs`, and `Faiss`, including GridFS collections,
and ensure the required indexes already exist. See
[database configuration](../devops/02-database.md).

Optionally set `GA4_API_SECRET` on production for MCP tool metrics and configure the
Redis variables documented in [system monitor](../frontend/system_monitor.md).
Testing MCP metrics remain disabled. The old `mcp_cloud/app.py` Streamlit wrapper is
not used by the Render Blueprint and can remain only as a transition/legacy entrypoint.

Render Free web services spin down after 15 minutes without inbound traffic and can
take about a minute to wake. The free instance hours are shared across the workspace;
free services can also be suspended for usage limits or external-traffic patterns.
Render explicitly cautions against using Free instances for production applications.
The Free plan, Atlas limits, and this workload's memory/concurrency fit are not
reliability guarantees. Measure and verify them before relying on the service.

The Render service names are chosen to match the supplied `onrender.com` domains.
If Render assigns a different domain, update the corresponding website or MCP URL
in `system_common/DeploymentSetup.py` and redeploy so generated links, analytics
origins and MCP host validation agree. Verify both websites, MCP `/health`,
initialization and tool discovery,
and a real read-only research call against each environment. Local tests do not
prove that Render, Atlas permissions/network access, the assigned URLs, or resource
fit are correct. A browser visiting the MCP root sees protocol responses, not the
translated information page; the website's MCP setup page is the user guide.

## GA4 MCP metrics

When `GA4_API_SECRET` is configured, successful and failed tool executions send
a `mcp_tool_call` event to the existing GA4 web stream. Events contain only the tool name, outcome
(`success` or `failure`), and duration in milliseconds; prompts, tool arguments,
source/entity data, client addresses, and user identifiers are not sent. GA4
uses one synthetic MCP server client ID, so MCP events do not identify or count
individual chat users. Calls that fail before a tool function runs (for example,
invalid JSON-RPC or tool arguments rejected during schema validation) are not
included. Delivery is asynchronous and best-effort.

Create a **Measurement Protocol API secret** for the existing web stream in
Google Analytics: **Admin → Data streams → Eitz Habina web stream →
Measurement Protocol API secrets → Create**. Set its value as `GA4_API_SECRET`
in the MCP host's environment; do not put it in the repository or MCP client URL.
`GA4_MEASUREMENT_ID` is optional and defaults to the existing
`G-9ZHLKD65GM` web stream. MCP clients do not need the secret or any additional
setup.

MCP tool calls are never sent to analytics on `render_testing`. Elsewhere, add
`?admin=true` to the server URL to opt out (for example
`https://eitz-habina-prod-mcp.onrender.com/?admin=true`). This is an analytics
opt-out, not authentication or access control. `admin=false` explicitly enables
collection for that MCP connection; invalid or repeated conflicting values
fail closed as opted out. The MCP setup page does not advertise a separate admin URL.

The server exposes read-only tools for entity discovery and details, source
search and text, numbers and units, places visited, family graphs, and
ancestor/descendant lines. Entity matches are suggestions, not identity
assertions. Search results contain summaries and source keys; full Hebrew or
English text is retrieved separately in bounded chunks. Results include
pagination information. Source summaries and number occurrences include a
`sefaria_url` when a supported source reference can be constructed. Server
instructions ask clients to list relevant sources with these links in research
answers, search words separately in English and Hebrew, and check both food and
plant entity types for food or plant queries. Client compliance depends on the
MCP client and its model. The studied-from graph and studiedFrom and
disagreedWith relationships are deliberately excluded everywhere, as are
symbols and unavailable source filters. Similarity text reorders structural
matches; it does not filter them.

## Tool reference

The MCP setup page includes a bilingual, collapsible overview of the research
flow and these tools, with their main inputs and outputs.

All list tools use `offset` (default `0`) and `limit` (default `20`, maximum
`50`) unless noted. Continue with the returned `next_offset`; a `null` value
means there are no more results. Tool arguments are JSON objects.

| Tool | Use | Key arguments and example |
|---|---|---|
| `find_entities` | Find or list people, places, nations, tribes, numbers, animals, foods, or plants. Approximate name matches are candidates. | `entity_type` required; optional `name`. People filters: `is_woman`, `is_non_jew`, `is_group`, `roles`, `time_periods`; place filter: `place_types`. Example: `{"entity_type":"people","name":"Rabbi Ami"}` |
| `get_entity` | Get details and paginated relationships for a person, place, nation, or tribe. | `entity_type` and `key` required. Example: `{"entity_type":"people","key":"<entity_key>"}` |
| `search_sources` | Find source summaries by entity/relationship keys and optional text or source filters. Text must be Hebrew or English, not a mixture. Text similarity ranks structural matches; it is not a text filter. | Optional `entity_keys`, `relationship_keys`, `text`, `match_all_entities`, `source_types` (`TN`, `BT`), and `passage_types`. Example: `{"entity_keys":["<entity_key>"],"text":"almond"}` |
| `get_source_text` | Retrieve a bounded chunk of a source in English or Hebrew. | Required `key`, `language` (`en` or `he`); optional `offset`, `max_characters` (default `5000`, maximum `10000`). Example: `{"key":"<source_key>","language":"en"}` |
| `search_number` | Find occurrences of a whole number greater than 1 or a nonzero fraction other than 1. | Required `value`. Example: `{"value":"7"}` |
| `list_units` | List number units, optionally filtered by part of a name. | Optional `name`. Example: `{"name":"days"}` |
| `search_unit` | Find number occurrences for an English unit name. | Required `unit`, preferably from `list_units`. Example: `{"unit":"days"}` |
| `places_visited` | Find recorded visits, births, or deaths for a person or place. | Required `key` and `entity_type` (`people` or `places`). Example: `{"key":"<entity_key>","entity_type":"people"}` |
| `family_tree` | Get a family graph around a person, including relationship keys for source searches. | Required `key`; optional `depth` (`1` or `2`). Example: `{"key":"<person_key>","depth":1}` |
| `lineage_candidates` | List people reachable from a person in an ancestor or descendant direction. | Required `start_key` and `direction` (`ancestors` or `descendants`). Example: `{"start_key":"<person_key>","direction":"ancestors"}` |
| `lineage` | Find one shortest recorded parent-child line between two people. | Required `start_key`, `target_key`, and `direction` (`ancestors` or `descendants`). Example: `{"start_key":"<person_key>","target_key":"<person_key>","direction":"ancestors"}` |

`get_source_text` uses character-based pagination instead of `limit`; its
`offset` defaults to `0`. Entity and relationship keys should come from tool
results rather than being guessed.

## Health endpoint and call audit

`GET /health` on the MCP returns JSON with CPU/memory stats, uptime, tools exposed,
and calls since start. It is read by `/system_monitor`; it confirms the server is
running, not that MongoDB queries will succeed. Every tool call is also
written to the capped Redis list `eitz:{DEPLOYMENT_SETUP}:mcp_calls` (last 100) with tool,
outcome, duration, clipped arguments and a pseudonymous session id (caller IP via
`X-Forwarded-For` + user agent, or `Mcp-Session-Id` when sent). See
[system_monitor](../frontend/system_monitor.md).

## Local server and deployment boundaries

To run the Render ASGI entrypoint locally, configure the selected reader,
`DEPLOYMENT_SETUP`, and then run
`python -m uvicorn mcp_render.app:app --host 127.0.0.1 --port 8502`. It serves MCP
at `/` and health at `/health`. The MCP server is a separate process from the website.

Hosted credentials must use a MongoDB user with
**read only** access to the `Sources`, `Graphs`, and `Faiss` databases, including
the GridFS collections. MongoDB permissions, not MCP tool annotations, enforce the
read-only guarantee. Existing indexes must already be present, since app startup
deliberately does not create them.

Population scripts use the selected writer only when `EITZ_DB_READ_ONLY=false`, with
an additional production confirmation.

The MCP validates the public host and allows requests with no Origin header
(as for server-to-server clients), or the site's own Origin. Browser-direct
cross-origin clients are not enabled. The server does not expose environment
variables, database credentials, raw backend errors, arbitrary Mongo queries,
or database write operations.

After deployment, verify the website, MCP initialization and tool discovery, a
source search with both languages, fuzzy entity disambiguation, a number search,
a family graph and its supporting sources. Also verify that the studied-from
relationship types and symbols are rejected, that the read-only account cannot
write, and that concurrent similarity searches fit the active host's memory and
timeout limits.
