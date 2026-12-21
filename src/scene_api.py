"""Local, token-protected bridge to the live Qt scene."""
import asyncio
import hmac
import json
import os
import secrets

MAX_BODY = 256 * 1024

class SceneAPI:
    def __init__(self, window):
        self.window = window
        self.token = os.environ.get('ASKIT_API_TOKEN') or secrets.token_urlsafe(32)
        self.server = None

    async def start(self):
        port = int(os.environ.get('ASKIT_API_PORT', '8765'))
        self.server = await asyncio.start_server(self.handle, '127.0.0.1', port, limit=MAX_BODY + 8192)
        print(f'Askit API: http://127.0.0.1:{port}', flush=True)
        print(f'Bearer token: {self.token}', flush=True)

    async def handle(self, reader, writer):
        status, response = 500, {'error': 'Internal error'}
        try:
            header = await asyncio.wait_for(reader.readuntil(b'\r\n\r\n'), 5)
            if len(header) > 8192:
                raise ValueError('Headers too large')
            lines = header.decode('iso-8859-1').split('\r\n')
            method, path, _ = lines[0].split(' ')
            headers = {}
            for line in lines[1:]:
                if line:
                    key, value = line.split(':', 1)
                    key = key.strip().lower()
                    if key in headers:
                        raise ValueError('Duplicate header')
                    headers[key] = value.strip()
            if headers.get('transfer-encoding'):
                raise ValueError('Transfer-Encoding is not supported')
            auth = headers.get('authorization', '')
            if not hmac.compare_digest(auth, 'Bearer ' + self.token):
                status, response = 401, {'error': 'Unauthorized'}
            elif method == 'GET' and path == '/health':
                scene = self.window.render_panel.scene
                status, response = 200, {'scene_ready': scene is not None}
            elif method == 'GET' and path == '/scene':
                scene = self.window.render_panel.scene
                if scene is None:
                    status, response = 503, {'error': 'Scene is unavailable'}
                else:
                    status, response = 200, {'objects': [str(m) for m in scene.mobjects], 'time': scene.timeline.current_time, 'duration': scene.timeline.total_duration, 'playing': scene.timeline.is_playing}
            elif method == 'POST' and path == '/execute':
                length = int(headers.get('content-length', '-1'))
                if length < 0 or length > MAX_BODY:
                    raise ValueError('Invalid Content-Length')
                body = await asyncio.wait_for(reader.readexactly(length), 5)
                data = json.loads(body.decode('utf-8'))
                if not isinstance(data, dict) or not isinstance(data.get('code'), str):
                    raise ValueError('Expected JSON object with string code')
                response = self.window.execute_api_code(data['code'])
                status = 200 if response.get('success') else 422
            else:
                status, response = 404, {'error': 'Not found'}
        except (ValueError, UnicodeError, json.JSONDecodeError, asyncio.IncompleteReadError, asyncio.LimitOverrunError, asyncio.TimeoutError) as exc:
            status, response = 400, {'error': str(exc)}
        except Exception as exc:
            status, response = 500, {'error': str(exc)}
        data = json.dumps(response, ensure_ascii=False, default=str).encode('utf-8')
        writer.write(f'HTTP/1.1 {status} Response\r\nContent-Type: application/json; charset=utf-8\r\nContent-Length: {len(data)}\r\nConnection: close\r\n\r\n'.encode('ascii') + data)
        try:
            await writer.drain()
        finally:
            writer.close()
            await writer.wait_closed()
