"""Small same-origin HTTP surface for the control plane and product demo."""

from __future__ import annotations

import json
import mimetypes
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import unquote, urlparse

from .models import CandidateManifest, FoundryPolicy
from .orchestrator import decide, verify_adoption_receipt, verify_decision


MAX_REQUEST_BYTES = 256 * 1024


def _repository_root() -> Path:
    return Path(__file__).resolve().parents[2]


class FoundryHandler(BaseHTTPRequestHandler):
    server_version = "Foundry/0.1"

    def _headers(self, status: int, content_type: str) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", "DENY")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; script-src 'self'; style-src 'self'; "
            "img-src 'self' data:; connect-src 'self'; frame-ancestors 'none'",
        )
        self.end_headers()

    def _json(self, status: int, value: Any) -> None:
        body = json.dumps(value, sort_keys=True, ensure_ascii=False).encode("utf-8")
        self._headers(status, "application/json; charset=utf-8")
        self.wfile.write(body)

    def _read_json(self) -> dict[str, Any]:
        raw_length = self.headers.get("Content-Length")
        if raw_length is None:
            raise ValueError("content_length_required")
        try:
            length = int(raw_length)
        except ValueError as exc:
            raise ValueError("invalid_content_length") from exc
        if length < 1 or length > MAX_REQUEST_BYTES:
            raise ValueError("request_size_out_of_bounds")
        try:
            value = json.loads(self.rfile.read(length))
        except (json.JSONDecodeError, UnicodeDecodeError) as exc:
            raise ValueError("invalid_json") from exc
        if not isinstance(value, dict):
            raise ValueError("request_must_be_object")
        return value

    def do_GET(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        if path == "/healthz":
            self._json(
                HTTPStatus.OK,
                {
                    "status": "ok",
                    "service": "cyberelf-foundry",
                    "mode": "fail-closed-control-plane",
                },
            )
            return
        if path == "/v1/catalog":
            self._json(
                HTTPStatus.OK,
                {
                    "schema_version": "1.0",
                    "authorities": {
                        "saliencelean": "formal proof receipts",
                        "whetstone": "paired empirical promotion receipts",
                        "backplane": "signed deployment and execution receipts",
                    },
                    "decisions": ["PASS", "BLOCK"],
                    "boundary": (
                        "Foundry does not train models, write proofs, or grade its own "
                        "candidates. It composes independent vetoes and records adoption."
                    ),
                },
            )
            return
        if path == "/v1/reference":
            reference = _repository_root() / "evidence" / "reference_cycle" / "bundle.json"
            if not reference.is_file():
                self._json(
                    HTTPStatus.NOT_FOUND,
                    {"error": "reference_cycle_not_built"},
                )
            else:
                self._headers(HTTPStatus.OK, "application/json; charset=utf-8")
                self.wfile.write(reference.read_bytes())
            return
        self._serve_static(path)

    def do_POST(self) -> None:  # noqa: N802
        path = urlparse(self.path).path
        try:
            payload = self._read_json()
            if path == "/v1/decide":
                candidate = CandidateManifest.model_validate(payload.get("candidate"))
                policy = FoundryPolicy.model_validate(payload.get("policy") or {})
                formal = payload.get("formal_receipts")
                empirical = payload.get("empirical_receipt")
                if not isinstance(formal, list) or not isinstance(empirical, dict):
                    raise ValueError("formal_and_empirical_receipts_required")
                self._json(
                    HTTPStatus.OK,
                    decide(candidate, formal, empirical, policy),
                )
                return
            if path == "/v1/verify":
                receipt = payload.get("receipt")
                if not isinstance(receipt, dict):
                    raise ValueError("receipt_required")
                kind = receipt.get("receipt_kind")
                if kind == "foundry-admission":
                    result = verify_decision(receipt)
                elif kind == "foundry-adoption":
                    result = verify_adoption_receipt(receipt)
                else:
                    raise ValueError("unsupported_receipt_kind")
                self._json(HTTPStatus.OK, result)
                return
            self._json(HTTPStatus.NOT_FOUND, {"error": "not_found"})
        except Exception as exc:
            self._json(
                HTTPStatus.BAD_REQUEST,
                {"error": type(exc).__name__, "detail": str(exc)[:500]},
            )

    def _serve_static(self, request_path: str) -> None:
        static_root = _repository_root() / "app" / "dist"
        relative = unquote(request_path).lstrip("/") or "index.html"
        target = (static_root / relative).resolve()
        if static_root.resolve() not in target.parents and target != static_root.resolve():
            self._json(HTTPStatus.NOT_FOUND, {"error": "not_found"})
            return
        if target.is_dir():
            target = target / "index.html"
        if not target.is_file() and "." not in Path(relative).name:
            target = static_root / "index.html"
        if not target.is_file():
            self._json(HTTPStatus.NOT_FOUND, {"error": "site_not_built"})
            return
        mime = mimetypes.guess_type(target.name)[0] or "application/octet-stream"
        self._headers(HTTPStatus.OK, f"{mime}; charset=utf-8" if mime.startswith("text/") else mime)
        self.wfile.write(target.read_bytes())

    def log_message(self, format: str, *args: object) -> None:
        return


def serve(host: str = "127.0.0.1", port: int = 8787) -> None:
    server = ThreadingHTTPServer((host, port), FoundryHandler)
    try:
        server.serve_forever()
    finally:
        server.server_close()
