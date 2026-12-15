"""Demo HTTP server: a fake login form over plain HTTP, for the sniffer demonstration."""

import socket
from http.server import BaseHTTPRequestHandler, HTTPServer

PORT = 8000

PAGE = """<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>Demo login</title></head>
<body style="font-family: sans-serif; max-width: 320px; margin: 60px auto;">
<h2>Demo login (fake data)</h2>
<form method="POST" action="/login">
<p><label>User<br><input name="usuario" required></label></p>
<p><label>Password<br><input name="senha" type="password" required></label></p>
<p><button type="submit">Enter</button></p>
</form>
</body>
</html>"""

RESULT = """<!DOCTYPE html>
<html>
<head><meta charset="utf-8"><title>Demo result</title></head>
<body style="font-family: sans-serif; max-width: 320px; margin: 60px auto;">
<h2>Received (demo, nothing saved)</h2>
<p><a href="/">Back</a></p>
</body>
</html>"""


class DemoHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self._send(PAGE)

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        self.rfile.read(length)
        self._send(RESULT)

    def _send(self, html):
        body = html.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format, *args):
        pass


def lan_ip():
    """Returns this PC's address on the local network."""
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.connect(("8.8.8.8", 80))
        return s.getsockname()[0]


if __name__ == "__main__":
    print(f"Demo server running at http://{lan_ip()}:{PORT}")
    print("Open this address on the phone. Press Ctrl+C to stop.")
    HTTPServer(("0.0.0.0", PORT), DemoHandler).serve_forever()