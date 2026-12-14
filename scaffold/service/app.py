#!/usr/bin/env python3
"""Toy service for rehearsing the Dark Factory run.

This exists so a seat can practise the loop — start, health-check, be modified — without
touching the real submission. It is deliberately tiny and obviously incomplete.

It is NOT the app you submit. Code a human wrote by hand does not count as a stage; the
submitted service must come out of the BAND room. Keep this file, or delete it once your
band has its own starting point.
"""

from __future__ import annotations

import argparse
import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

SERVICE_NAME = "toy-service"
VERSION = "0.1.0"


def health_payload() -> dict:
    return {"ok": True, "service": SERVICE_NAME, "version": VERSION}


class Handler(BaseHTTPRequestHandler):
    server_version = "ToyService/" + VERSION

    def _send(self, status: int, body: dict) -> None:
        raw = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def do_GET(self) -> None:  # noqa: N802 - stdlib naming
        path = urlparse(self.path).path.rstrip("/") or "/"
        if path == "/health":
            self._send(200, health_payload())
            return
        if path == "/":
            self._send(200, {"service": SERVICE_NAME, "hint": "the band replaces this with the real surface"})
            return
        self._send(404, {"ok": False, "reason": "not implemented yet"})

    def log_message(self, fmt: str, *args) -> None:  # keep container logs readable
        return


def make_server(host: str = "127.0.0.1", port: int = 8080) -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), Handler)


def main() -> None:
    parser = argparse.ArgumentParser(description="toy service")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8080)
    args = parser.parse_args()
    httpd = make_server(args.host, args.port)
    print(f"{SERVICE_NAME} listening on {args.host}:{args.port}", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.shutdown()


if __name__ == "__main__":
    main()
