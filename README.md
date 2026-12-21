<div align="center">

**[English](README.md)** | **[中文](README_CN.md)**

<img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=700&size=60&pause=1000&color=000000&center=true&vCenter=true&repeat=false&width=250&height=80&lines=Ask%E2%9C%A6t." alt="Askit Logo" />

### Agent-driven scene display

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg?style=for-the-badge)](https://www.gnu.org/licenses/gpl-3.0)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org/)

</div>

Askit. is a local visual display for agent-generated ManimGL scenes. An external agent supplies code through MCP or the localhost HTTP API; the desktop window displays the scene and retains camera, timeline, playback, and interactive controls. There is no built-in chat or model provider.

[Original Askit. and its previous README](https://github.com/Andante-Assai/Askit./tree/0615a2392e3c8076cdba953d18b05079a97a5903) · [中文说明](README_CN.md)

## Start the display

On Windows, double-click `启动 Askit.cmd`, or run:

```powershell
.\.venv\Scripts\python.exe run.py
```

For a fresh installation with Python 3.11:

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run.py
```

The display starts an HTTP server on `127.0.0.1:8765`. Its console prints a fresh bearer token. `ASKIT_API_PORT` changes the port and `ASKIT_API_TOKEN` specifies a token instead of generating one. Closing the display stops the API.

## MCP

The included MCP server uses stdio and connects to a **running** Askit display. Set the same token and port in both processes. For example, launch the display from PowerShell:

```powershell
$env:ASKIT_API_TOKEN = 'replace-with-a-long-random-token'
.\.venv\Scripts\python.exe run.py
```

Configure an MCP client with absolute paths and the same token:

```json
{
  "mcpServers": {
    "askit": {
      "command": "C:\\Askit\\.venv\\Scripts\\python.exe",
      "args": ["C:\\Askit\\mcp_server.py"],
      "env": { "ASKIT_API_TOKEN": "replace-with-a-long-random-token", "ASKIT_API_PORT": "8765" }
    }
  }
}
```

Tools: `scene_health`, `scene_state`, and `execute_scene_code(code)`. For example, `self.add(Circle())` adds a circle to the active scene. The API executes on the GUI thread; long-running code blocks the window.

## HTTP API

Each request requires `Authorization: Bearer <token>` and returns JSON.

- `GET /health`: availability and `scene_ready`.
- `GET /scene`: current object list and timeline state.
- `POST /execute`: JSON `{"code":"self.add(Circle())"}`; execution errors return HTTP 422.

```powershell
$headers = @{ Authorization = 'Bearer replace-with-a-long-random-token' }
$body = @{ code = 'self.add(Circle())' } | ConvertTo-Json
Invoke-RestMethod http://127.0.0.1:8765/execute -Method Post -Headers $headers -ContentType 'application/json' -Body $body
```

Code executes with the current user's full permissions. Only connect trusted clients and keep the token private. The HTTP service is bound to localhost.

## Scope and limitations

The display is an agent-controlled frontend with a visible window, not a windowless renderer. It retains the upstream ManimGL scene and timeline implementation. The upstream snapshot refers to `askit_physics_py`, which is not included in the repository; the Bullet physics integration therefore requires that separate native module. LaTeX-dependent content also needs a local LaTeX installation. Complex animations, 3D rendering and physics have not been comprehensively validated.

GPL-3.0; see [LICENSE](LICENSE).
