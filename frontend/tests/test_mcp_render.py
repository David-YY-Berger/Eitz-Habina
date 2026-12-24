import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]


class McpRenderTests(unittest.TestCase):
    def test_render_asgi_app_serves_health_and_mcp(self):
        script = """
import os
from starlette.testclient import TestClient
from mcp_render.app import app

assert os.environ["EITZ_DB_READ_ONLY"] == "true"
with TestClient(app, base_url="http://eitz-habina-mcp-testing.onrender.com") as client:
    health = client.get("/health")
    assert health.status_code == 200, health.text
    assert health.json()["status"] == "ok"
    response = client.post("/", headers={"Accept": "application/json, text/event-stream"}, json={
        "jsonrpc": "2.0", "id": 1, "method": "initialize",
        "params": {
            "protocolVersion": "2025-03-26", "capabilities": {},
            "clientInfo": {"name": "test", "version": "1"},
        },
    })
    assert response.status_code == 200, response.text
    assert response.json()["result"]["serverInfo"]["name"] == "Eitz Habina"
    listing = client.post("/", headers={"Accept": "application/json, text/event-stream"}, json={
        "jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {},
    })
    assert listing.status_code == 200, listing.text
    assert "find_entities" in {tool["name"] for tool in listing.json()["result"]["tools"]}
"""
        env = os.environ.copy()
        env.update({
            "DEPLOYMENT_SETUP": "streamlit_testing",
            "EITZ_DB_READ_ONLY": "false",
            "GA4_API_SECRET": "",
        })
        result = subprocess.run(
            [sys.executable, "-c", script], cwd=ROOT, env=env,
            capture_output=True, text=True, timeout=60,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
