"""ASGI entrypoint for the Render-hosted research MCP."""

import os

from starlette.types import ASGIApp


def create_app() -> ASGIApp:
    from system_common.DeploymentSetup import get_deployment_setup

    get_deployment_setup()
    os.environ["EITZ_DB_READ_ONLY"] = "true"

    from research_mcp import mcp

    mcp.settings.streamable_http_path = "/"
    return mcp.streamable_http_app()


app: ASGIApp = create_app()
