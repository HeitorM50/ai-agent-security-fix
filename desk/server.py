"""The Approval Desk web page. Run it with: python -m desk

It uses only Python's standard library, so nothing needs to be installed,
and it listens on this computer only (127.0.0.1).
"""

import json
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

from .audit import LOG
from .core import run
from .scenarios import SCENARIOS

PAGE = Path(__file__).with_name("page.html")
HOST, PORT = "127.0.0.1", 8765


class Desk(BaseHTTPRequestHandler):
    def send(self, status, body, kind, filename=None):
        data = body if isinstance(body, bytes) else body.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", kind + "; charset=utf-8")
        if filename:
            self.send_header("Content-Disposition", f'attachment; filename="{filename}"')
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        if self.path == "/":
            self.send(200, PAGE.read_bytes(), "text/html")
        elif self.path == "/api/scenarios":
            self.send(200, json.dumps(SCENARIOS), "application/json")
        elif self.path == "/api/audit":
            self.send(200, json.dumps(LOG.rows), "application/json")
        elif self.path == "/api/audit.csv":
            self.send(200, LOG.to_csv(), "text/csv", filename="black-box-report.csv")
        else:
            self.send(404, "Not found", "text/plain")

    def do_POST(self):
        if self.path not in ("/api/run", "/api/decision", "/api/audit/clear"):
            self.send(404, "Not found", "text/plain")
            return
        try:
            body = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))))
            if self.path == "/api/audit/clear":
                LOG.clear()
                reply = {"ok": True}
            elif self.path == "/api/decision":
                LOG.record_decision(str(body["tool"]), dict(body["args"]), bool(body["approved"]))
                reply = {"ok": True}
            else:
                decisions = body.get("decisions", {})
                reply = run(body.get("payload", {}), decisions)
                if not decisions:  # a new request: write down what the desk found
                    LOG.record_attempt(reply)
        except (ValueError, TypeError, KeyError) as problem:
            self.send(400, json.dumps({"error": str(problem)}), "application/json")
            return
        self.send(200, json.dumps(reply), "application/json")

    def log_message(self, *args):
        pass  # keep the terminal quiet


def main():
    server = HTTPServer((HOST, PORT), Desk)
    url = f"http://{HOST}:{PORT}/"
    print(f"Approval Desk is open at {url}  (press Ctrl+C to stop)")
    threading.Timer(0.5, lambda: webbrowser.open(url)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopped.")


if __name__ == "__main__":
    main()
