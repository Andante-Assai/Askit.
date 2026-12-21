"""MCP stdio bridge to a running local Askit display."""
import os
import httpx
from mcp.server.fastmcp import FastMCP

mcp = FastMCP('Askit Scene Display')

def _request(method: str, path: str, payload: dict | None = None) -> dict:
    token = os.environ.get('ASKIT_API_TOKEN')
    if not token:
        raise ValueError('Set ASKIT_API_TOKEN to the token used by the running Askit display.')
    port = int(os.environ.get('ASKIT_API_PORT', '8765'))
    try:
        response = httpx.request(method, f'http://127.0.0.1:{port}{path}', headers={'Authorization': f'Bearer {token}'}, json=payload, timeout=60.0, trust_env=False)
    except httpx.HTTPError as exc:
        raise RuntimeError(f'Cannot reach the Askit display on port {port}. Start it first. {exc}') from exc
    try:
        result = response.json()
    except ValueError:
        response.raise_for_status()
        raise RuntimeError('Askit returned invalid JSON')
    if response.is_error:
        raise RuntimeError(f'Askit returned HTTP {response.status_code}: {result}')
    return result

@mcp.tool()
def scene_health() -> dict:
    """Check whether the local Askit display and its scene are ready."""
    return _request('GET', '/health')

@mcp.tool()
def scene_state() -> dict:
    """Read the current scene objects and animation timeline state."""
    return _request('GET', '/scene')

@mcp.tool()
def execute_scene_code(code: str) -> dict:
    """Execute trusted Python/ManimGL code in the visible scene; self is the scene. This has full user privileges."""
    return _request('POST', '/execute', {'code': code})

if __name__ == '__main__':
    mcp.run(transport='stdio')
