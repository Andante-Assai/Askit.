<div align="center">

**[English](README.md)** | **[中文](README_CN.md)**

<img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=700&size=60&pause=1000&color=000000&center=true&vCenter=true&repeat=false&width=250&height=80&lines=Ask%E2%9C%A6t." alt="Askit Logo" />

### 面向 Agent 的场景显示端

[![License: GPL v3](https://img.shields.io/badge/License-GPLv3-blue.svg?style=for-the-badge)](https://www.gnu.org/licenses/gpl-3.0)
[![Python](https://img.shields.io/badge/Python-3.11+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org/)

</div>

Askit. 是面向外部 Agent 的本地可视化显示端。Agent 通过 MCP 或本机 HTTP 接口提交 ManimGL 场景代码，桌面窗口显示结果，保留视角、时间轴、播放和交互控件。程序本身不包含聊天框或模型供应商。

[查看原版 Askit. 与旧版 README](https://github.com/Andante-Assai/Askit./tree/0615a2392e3c8076cdba953d18b05079a97a5903) · [English](README.md)

## 启动

Windows 下双击 `启动 Askit.cmd`，或在项目目录执行：

```powershell
.\.venv\Scripts\python.exe run.py
```

新环境使用 Python 3.11，运行 `py -3.11 -m venv .venv`，然后执行 `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`。服务默认监听 `127.0.0.1:8765`，启动控制台会显示随机令牌。`ASKIT_API_PORT` 可改端口，`ASKIT_API_TOKEN` 可指定固定令牌；关闭窗口会停止服务。

## MCP 接入

先启动显示端，再由 MCP 客户端启动 `mcp_server.py`。两边必须使用相同令牌及端口。请使用 ASCII 字符生成足够长的随机令牌，并替换示例值。例如在 PowerShell 中启动显示端：

```powershell
$env:ASKIT_API_TOKEN = 'replace-with-a-long-random-token'
.\.venv\Scripts\python.exe run.py
```

将下面配置加入 MCP 客户端，路径按实际安装位置修改：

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

工具为 `scene_health`、`scene_state` 和 `execute_scene_code(code)`。例如 `self.add(Circle())` 会向当前画面添加圆形。代码在界面线程执行，长时间任务会阻塞画面。

## HTTP 接口

请求需带 `Authorization: Bearer <令牌>`，响应为 JSON：

- `GET /health`：检查服务和场景是否就绪。
- `GET /scene`：读取对象列表和时间轴状态。
- `POST /execute`：提交 `{"code":"self.add(Circle())"}`；代码执行失败返回 HTTP 422。

```powershell
$headers = @{ Authorization = 'Bearer replace-with-a-long-random-token' }
$body = @{ code = 'self.add(Circle())' } | ConvertTo-Json
Invoke-RestMethod http://127.0.0.1:8765/execute -Method Post -Headers $headers -ContentType 'application/json' -Body $body
```

提交的代码具有当前用户的完整权限，请只连接可信客户端并保护令牌。HTTP 服务只监听本机。

## 当前范围

这是没有聊天框、由外部 Agent 控制的**可见窗口显示端**，并非完全无窗口渲染。上游源码引用的 `askit_physics_py` 原生模块未包含在仓库中，因此 Bullet 物理集成还需单独提供该模块。LaTeX 内容还需要本机安装 LaTeX。复杂动画、3D 和物理功能尚未全面验证。

采用 GPL-3.0 协议，详见 [LICENSE](LICENSE)。
