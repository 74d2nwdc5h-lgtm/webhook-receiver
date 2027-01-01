import os, json, threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SECRET = os.environ.get('WEBHOOK_SECRET', '')
seq = 0
lock = threading.Lock()

class H(BaseHTTPRequestHandler):
    def _send(self, code, obj):
        body = json.dumps(obj).encode()
        self.send_response(code)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Content-Length', str(len(body)))
        self.end_headers()
        self.wfile.write(body)
    def do_GET(self):
        if self.path.split('?')[0] == '/marker':
            with lock:
                self._send(200, {'seq': seq})
        elif self.path.split('?')[0] in ('/', '/health'):
            self._send(200, {'ok': True})
        else:
            self._send(404, {'error': 'not found'})
    def do_POST(self):
        global seq
        if not SECRET or self.headers.get('Authorization', '') != 'Bearer ' + SECRET:
            self._send(401, {'error': 'unauthorized'})
            return
        length = int(self.headers.get('Content-Length') or 0)
        if length:
            self.rfile.read(length)
        with lock:
            seq += 1
            current = seq
        self._send(200, {'seq': current})
    def log_message(self, *args):
        pass

if __name__ == '__main__':
    port = int(os.environ.get('PORT', '8080'))
    ThreadingHTTPServer(('0.0.0.0', port), H).serve_forever()
