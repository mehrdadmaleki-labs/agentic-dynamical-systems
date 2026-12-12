"""Local HTTP interface to the existing V04 numerical engine."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import json
import math
import numpy as np
from control import simulate, matrices


def calculate(p):
    if not isinstance(p, dict):
        raise ValueError('Expected JSON object')
    def number(key, default, low, high):
        value = p.get(key, default)
        if isinstance(value, bool) or not isinstance(value, (int, float)) or not math.isfinite(value) or not low <= value <= high:
            raise ValueError(f'{key} must be between {low} and {high}')
        return float(value)
    kp = number('kp', 3, 0, 8); kd = number('kd', 2, 0, 6)
    c = number('c', .5, 0, 4); e = number('error', .2, -1.5, 1.5)
    w = number('velocity', 0, -3, 3); duration = number('duration', 10, 2, 20)
    limit = None if p.get('limit') is None else number('limit', 1, .05, 10)
    steps = round(duration / .02)
    t, z, u = simulate([e,w], c, kp, kd, duration/steps, steps, limit)
    _, free, _ = simulate([e,w], c, 0, 0, duration/steps, steps)
    A,B = matrices(c)
    poles = np.linalg.eigvals(A-B@np.array([[kp,kd]]))
    r = max(poles.real)
    return dict(t=t.tolist(), controlled=z.tolist(), free=free.tolist(), torque=u.tolist(), poles=[[float(a.real),float(a.imag)] for a in poles], stability='Locally asymptotically stable' if r < -1e-8 else 'Unstable' if r > 1e-8 else 'Linearisation inconclusive', peak=float(np.max(np.abs(u))))


class Handler(BaseHTTPRequestHandler):
    def reply(self, status, content, mime):
        self.send_response(status); self.send_header('Content-Type', mime); self.send_header('Content-Length', str(len(content))); self.send_header('Cache-Control','no-store'); self.end_headers(); self.wfile.write(content)
    def do_GET(self):
        if self.path == '/': self.reply(200, Path(__file__).with_name('dashboard.html').read_bytes(), 'text/html; charset=utf-8')
        else: self.reply(404,b'Not found','text/plain')
    def do_POST(self):
        if self.path != '/api/simulate': return self.reply(404,b'Not found','text/plain')
        try:
            n = int(self.headers.get('Content-Length', '0'))
            if not 0 < n <= 8192: raise ValueError('Invalid request length')
            result = calculate(json.loads(self.rfile.read(n)))
            self.reply(200,json.dumps(result,allow_nan=False).encode(),'application/json')
        except (ValueError, TypeError, OverflowError, FloatingPointError) as exc:
            self.reply(400,json.dumps({'error':str(exc)}).encode(),'application/json')

if __name__ == '__main__':
    ThreadingHTTPServer(('0.0.0.0', 8080), Handler).serve_forever()
