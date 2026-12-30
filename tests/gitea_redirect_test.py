#!/usr/bin/env python3
"""The Forgejo helper keeps its token on a same-host redirect and drops it on any other. Needs openssl."""
import http.server
import importlib.util
import os
import ssl
import subprocess
import sys
import tempfile
import threading
from pathlib import Path

HELPER = Path(__file__).resolve().parents[1] / "plugins/issue/skills/issue/scripts/gitea_api_issue.py"
sys.dont_write_bytecode = True
seen = {}


class Handler(http.server.BaseHTTPRequestHandler):
    def do_GET(self):
        path = self.path.removeprefix("/api/v1")
        if path in ("/away", "/renamed"):
            host = self.server.other if path == "/away" else self.server.server_port
            self.send_response(301)
            self.send_header("Location", f"https://localhost:{host}{path}-target")
            self.end_headers()
            return
        seen[path] = self.headers.get("Authorization")
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"[]")

    def log_message(self, *args):
        pass


def serve(context):
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    server.socket = context.wrap_socket(server.socket, server_side=True)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    return server


def main():
    with tempfile.TemporaryDirectory() as tmp:
        cert, key = os.path.join(tmp, "cert.pem"), os.path.join(tmp, "key.pem")
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1",
                        "-keyout", key, "-out", cert, "-subj", "/CN=localhost",
                        "-addext", "subjectAltName=DNS:localhost"], check=True, capture_output=True)
        os.environ["SSL_CERT_FILE"] = cert
        os.environ["no_proxy"] = "*"
        context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        context.load_cert_chain(cert, key)
        origin, other = serve(context), serve(context)
        origin.other = other.server_port

        spec = importlib.util.spec_from_file_location("helper", HELPER)
        helper = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(helper)
        for path in ("/renamed", "/away"):
            helper.call(f"localhost:{origin.server_port}", path, "SECRET")

    expected = {"/renamed-target": "token SECRET", "/away-target": None}
    assert seen == expected, f"got {seen}"
    print("gitea helper: redirect test passed")


if __name__ == "__main__":
    main()
