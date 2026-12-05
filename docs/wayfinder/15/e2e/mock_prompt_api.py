#!/usr/bin/env python3
"""Minimal in-memory stand-in for the public Prompt Library API.

Used only by docs/wayfinder/15/e2e/test_bridge.py. It implements the subset of
the Vela #1199 contract the T3/OpenCode bridge consumes.
"""

from __future__ import annotations

import json
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import unquote, urlparse

ADMIN_SECRET = "e2e-test-secret"


class Store:
    def __init__(self) -> None:
        self.prompts: dict[str, dict] = {}
        self.lock = threading.Lock()

    def put(self, payload: dict) -> dict:
        slug = payload["slug"]
        record = {
            "slug": slug,
            "title": payload.get("title", slug),
            "body": payload["body"],
            "expose_as_command": bool(payload.get("expose_as_command", False)),
        }
        with self.lock:
            self.prompts[slug] = record
        return dict(record)

    def get(self, slug: str) -> dict | None:
        with self.lock:
            record = self.prompts.get(slug)
        return dict(record) if record else None

    def all(self) -> list[dict]:
        with self.lock:
            return [dict(record) for record in self.prompts.values()]

    def set_exposed(self, slug: str, value: bool) -> bool:
        with self.lock:
            record = self.prompts.get(slug)
            if record is None:
                return False
            record["expose_as_command"] = value
        return True


STORE = Store()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args: object) -> None:
        return

    def _send(self, status: int, payload: object) -> None:
        raw = json.dumps(payload).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        self.wfile.write(raw)

    def _authorized(self) -> bool:
        return self.headers.get("X-Admin-Secret") == ADMIN_SECRET

    def _body(self) -> dict | None:
        try:
            length = int(self.headers.get("Content-Length", "0"))
        except ValueError:
            self._send(400, {"detail": "invalid Content-Length"})
            return None
        if not length:
            return {}
        try:
            return json.loads(self.rfile.read(length).decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            self._send(400, {"detail": "invalid JSON body"})
            return None

    def do_GET(self) -> None:
        path = urlparse(self.path).path
        if path == "/api/prompts":
            self._send(200, {"items": STORE.all()})
            return
        if path.startswith("/api/prompts/"):
            slug = unquote(path[len("/api/prompts/") :])
            record = STORE.get(slug)
            if record is None:
                self._send(404, {"detail": "not found"})
                return
            self._send(200, record)
            return
        self._send(404, {"detail": "not found"})

    def do_POST(self) -> None:
        if urlparse(self.path).path != "/api/prompts":
            self._send(404, {"detail": "not found"})
            return
        if not self._authorized():
            self._send(401, {"detail": "bad secret"})
            return
        payload = self._body()
        if payload is None:
            return
        if not isinstance(payload.get("slug"), str) or not payload["slug"]:
            self._send(422, {"detail": "slug must be a non-empty string"})
            return
        if not isinstance(payload.get("body"), str):
            self._send(422, {"detail": "body must be a string"})
            return
        if not isinstance(payload.get("expose_as_command", False), bool):
            self._send(422, {"detail": "expose_as_command must be a boolean"})
            return
        self._send(201, STORE.put(payload))

    def do_PATCH(self) -> None:
        path = urlparse(self.path).path
        if not path.startswith("/api/prompts/"):
            self._send(404, {"detail": "not found"})
            return
        if not self._authorized():
            self._send(401, {"detail": "bad secret"})
            return
        slug = unquote(path[len("/api/prompts/") :])
        payload = self._body()
        if payload is None:
            return
        if "expose_as_command" not in payload:
            self._send(422, {"detail": "expose_as_command required"})
            return
        if not isinstance(payload["expose_as_command"], bool):
            self._send(422, {"detail": "expose_as_command must be a boolean"})
            return
        if not STORE.set_exposed(slug, payload["expose_as_command"]):
            self._send(404, {"detail": "not found"})
            return
        self._send(200, STORE.get(slug))


def start_server() -> tuple[ThreadingHTTPServer, str]:
    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    host, port = server.server_address[:2]
    return server, f"http://{host}:{port}"


def stop_server(server: ThreadingHTTPServer) -> None:
    server.shutdown()
    server.server_close()
