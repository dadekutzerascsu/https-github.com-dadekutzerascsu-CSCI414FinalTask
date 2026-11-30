#!/usr/bin/env python3
import json
import os
import threading
import urllib.error
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

API_URL = os.getenv("API_UPSTREAM_URL", "http://172.28.20.10:8000")
MODE = {"value": "pass"}
STATS = {"requests": 0, "blocked": 0, "upstream": 0, "errors": 0}
LOCK = threading.Lock()


class NFVHandler(BaseHTTPRequestHandler):
    def send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format_string, *args):
        print("NFV - %s" % (format_string % args), flush=True)

    def do_GET(self):
        if self.path == "/nfv-health":
            self.send_json(200, {"status": "ok", "mode": MODE["value"], "function": "HTTP reverse-proxy"})
        elif self.path == "/nfv-state":
            with LOCK:
                payload = {"mode": MODE["value"], "stats": dict(STATS)}
            self.send_json(200, payload)
        elif self.path == "/nfv-policy":
            self.send_json(200, {"mode": MODE["value"]})
        else:
            self.forward_request()

    def do_POST(self):
        if self.path == "/policy":
            try:
                length = int(self.headers.get("Content-Length", "0"))
                payload = json.loads(self.rfile.read(length).decode("utf-8"))
                mode = payload.get("mode")
                if mode not in {"pass", "block"}:
                    raise ValueError("invalid mode")
                MODE["value"] = mode
                self.send_json(200, {"mode": mode})
            except (ValueError, json.JSONDecodeError):
                self.send_json(400, {"error": "mode must be pass or block"})
            return
        self.forward_request()

    def forward_request(self):
        with LOCK:
            STATS["requests"] += 1
        if MODE["value"] == "block":
            with LOCK:
                STATS["blocked"] += 1
            self.send_json(403, {"status": "blocked", "nfv": "policy-deny"})
            return

        target = API_URL + self.path
        headers = {key: value for key, value in self.headers.items()
                   if key.lower() not in {"host", "connection"}}
        body = None
        if self.command in {"POST", "PATCH", "PUT"}:
            length = int(self.headers.get("Content-Length", "0"))
            body = self.rfile.read(length)

        request = urllib.request.Request(target, data=body, headers=headers, method=self.command)
        try:
            with urllib.request.urlopen(request, timeout=10) as response:
                data = response.read()
                status = response.status
                response_headers = response.headers
        except urllib.error.HTTPError as exc:
            data = exc.read()
            status = exc.code
            response_headers = exc.headers
        except (urllib.error.URLError, TimeoutError) as exc:
            with LOCK:
                STATS["errors"] += 1
            self.send_json(502, {"status": "upstream-unreachable", "detail": str(exc)})
            return

        with LOCK:
            STATS["upstream"] += 1
        self.send_response(status)
        for key in ("Content-Type", "Content-Length"):
            value = response_headers.get(key)
            if value is not None:
                self.send_header(key, value)
        self.send_header("X-NFV-Processed", "true")
        self.end_headers()
        self.wfile.write(data)

    do_PUT = forward_request
    do_PATCH = forward_request
    do_DELETE = forward_request


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8000), NFVHandler)
    control = ThreadingHTTPServer(("0.0.0.0", 9000), NFVHandler)
    threading.Thread(target=control.serve_forever, daemon=True).start()
    print("NFV proxy listening on 8000; control listening on 9000", flush=True)
    server.serve_forever()
