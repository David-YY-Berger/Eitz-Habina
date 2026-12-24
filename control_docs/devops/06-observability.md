# Current observability

## System monitor

The public `/system_monitor` page is an implemented manual operations dashboard.
It reports web-process CPU, memory, disk and uptime; MCP health and resource data;
Redis availability and key counts; and recent UI/MCP audit events.

The MCP card is a reachability check. It does not prove MongoDB connectivity or a
successful research call.

## Redis audit store

Redis is optional. Audit writes use:

- `eitz:{DEPLOYMENT_SETUP}:actions`, capped at 30 UI events;
- `eitz:{DEPLOYMENT_SETUP}:mcp_calls`, capped at 100 MCP calls.

Each setup has a separate key namespace. Configuration supports a shared or
setup-specific Upstash REST credential pair and a legacy Redis URL. Missing or
unreachable Redis disables the audit without breaking the app.

The implementation and event schema are documented in
[system monitor details](../frontend/system_monitor.md).

## Current limits

- The dashboard is public and exposes resource figures and clipped recent events.
- Refresh is manual or browser-timer based; it does not provide server-side polling.
- It does not send alerts, calculate SLOs or archive logs.
- Browser GA4 analytics are separate from operational measurements.
- MCP calls rejected before tool execution may not be logged.

Baselines, alerting, smoke-test inventory, incident drills and proposed SLO work
belong in [the observability plan](../plans/06-observability.md).
