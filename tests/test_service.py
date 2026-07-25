from __future__ import annotations

import json
import threading
import urllib.request
from http.server import ThreadingHTTPServer

from foundry_control.service import FoundryHandler


def test_health_and_catalog():
    server = ThreadingHTTPServer(("127.0.0.1", 0), FoundryHandler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        base = f"http://127.0.0.1:{server.server_port}"
        health = json.load(urllib.request.urlopen(base + "/healthz"))
        catalog = json.load(urllib.request.urlopen(base + "/v1/catalog"))
        assert health["status"] == "ok"
        assert set(catalog["authorities"]) == {
            "saliencelean",
            "whetstone",
            "backplane",
        }
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)
