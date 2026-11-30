#!/usr/bin/env python3
import json
import os
import threading
import urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import HTTPError, URLError

NFV_URL = os.getenv("NFV_CONTROL_URL", "http://172.28.10.30:9000")
STATE_FILE = os.getenv("STATE_FILE", "/var/lib/sdn/policy.json")


def read_state():
    try:
        with open(STATE_FILE, "r", encoding="utf-8") as handle:
            return json.load(handle)
    except (FileNotFoundError, json.JSONDecodeError):
        return {
            "mode": "baseline",
            "forwarding_device": "docker-host",
            "nfv": "inactive",
            "rules": [],
        }


def write_state(state):
    os.makedirs(os.path.dirname(STATE_FILE), exist_ok=True)
    temporary = STATE_FILE + ".tmp"
    with open(temporary, "w", encoding="utf-8") as handle:
        json.dump(state, handle, indent=2)
        handle.write("\n")
    os.replace(temporary, STATE_FILE)


def call_nfv(mode):
    payload = json.dumps({"mode": mode}).encode("utf-8")
    request = urllib.request.Request(
        NFV_URL + "/policy",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=5) as response:
        return json.loads(response.read().decode("utf-8"))


class ControllerHandler(BaseHTTPRequestHandler):
    state_lock = threading.Lock()

    def send_json(self, status, payload):
        body = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, format_string, *args):
        print("%s - %s" % (self.address_string(), format_string % args), flush=True)

    def do_GET(self):
        if self.path == "/health":
            self.send_json(200, {"status": "ok", "control_plane": "sdn-controller"})
        elif self.path == "/state":
            self.send_json(200, read_state())
        else:
            self.send_json(404, {"error": "not found"})

    def do_POST(self):
        if self.path != "/policy":
            self.send_json(404, {"error": "not found"})
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = json.loads(self.rfile.read(length).decode("utf-8"))
            mode = payload.get("mode")
        except (ValueError, json.JSONDecodeError):
            self.send_json(400, {"error": "invalid JSON"})
            return

        if mode not in {"baseline", "enabled", "block"}:
            self.send_json(400, {"error": "mode must be baseline, enabled, or block"})
            return

        try:
            nfv_state = call_nfv("pass" if mode in {"enabled", "baseline"} else "block")
        except (HTTPError, URLError, TimeoutError, json.JSONDecodeError) as exc:
            self.send_json(503, {"error": "NFV control channel unavailable", "detail": str(exc)})
            return

        rules = (
            [
                "client:172.28.10.10 tcp/8000 -> nfv:172.28.10.30 -> api:172.28.20.10",
                "nfv: pass",
            ]
            if mode == "enabled"
            else (
                ["client:172.28.10.10 tcp/8000 -> nfv:172.28.10.30 -> denied"]
                if mode == "block"
                else ["client:172.28.10.10 tcp/8000 -> docker-host:172.28.10.1 -> api:172.28.20.10"]
            )
        )
        state = {
            "mode": mode,
            "forwarding_device": "nfv-python-forwarder" if mode != "baseline" else "docker-host",
            "nfv": nfv_state,
            "rules": rules,
        }
        with ControllerHandler.state_lock:
            write_state(state)
        self.send_json(200, state)


if __name__ == "__main__":
    server = ThreadingHTTPServer(("0.0.0.0", 8080), ControllerHandler)
    print("SDN controller listening on port 8080", flush=True)
    server.serve_forever()
