"""Runs the calculator on this computer only: python server.py"""
import json
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from calc.engine import Calculator

HOST, PORT = "127.0.0.1", 8321
PAGE = Path(__file__).parent / "web" / "index.html"
calculator = Calculator()


class Handler(BaseHTTPRequestHandler):
    def _send(self, status, body, kind="application/json"):
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def _local(self):
        # Stops other websites from reaching the calculator through the browser.
        return self.headers.get("Host") in (f"{HOST}:{PORT}", f"localhost:{PORT}")

    def do_GET(self):
        if not self._local() or self.path != "/":
            return self._send(404, b"{}")
        self._send(200, PAGE.read_bytes(), "text/html")

    def do_POST(self):
        if not self._local() or self.headers.get("Content-Type") != "application/json":
            return self._send(403, b"{}")
        try:
            data = json.loads(self.rfile.read(min(int(self.headers["Content-Length"]), 10000)))
            if self.path == "/evaluate":
                reply = calculator.evaluate(data["input"])
            elif self.path == "/graph":
                reply = {"points": calculator.sample(data["input"], float(data["low"]), float(data["high"]))}
            else:
                return self._send(404, b"{}")
        except Exception as error:  # every failure is shown on the calculator screen
            reply = {"error": str(error) or type(error).__name__}
        self._send(200, json.dumps(reply).encode())

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    print(f"Calculator running at http://{HOST}:{PORT}")
    HTTPServer((HOST, PORT), Handler).serve_forever()
