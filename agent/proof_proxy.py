"""The scope proxy: the only way out of the prover container (see docker-compose.yml).

Proof scripts run in the `prover` container, whose only network holds nothing but this proxy.
Every request the proxy forwards is checked against scope.yaml (re-read each time, so edits
apply at once). Whatever trick a script uses inside Python, the packets have nowhere else to go.

    python -m agent.proof_proxy [scope.yaml] [port]

Plain http goes through as a forwarded request; https through CONNECT. Both are scope-checked.
shortcut: no rate limit and no chunked request bodies, add them if proof scripts need them.
"""

from __future__ import annotations

import http.client
import socket
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from .scope import Scope, ScopeError

HOP_HEADERS = {"connection", "proxy-connection", "keep-alive", "transfer-encoding", "content-length",
               "proxy-authorization", "te", "upgrade"}


def _pipe(src: socket.socket, dst: socket.socket) -> None:
    try:
        while data := src.recv(65536):
            dst.sendall(data)
    except OSError:
        pass
    finally:
        for s in (src, dst):
            try:
                s.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass


def make_handler(scope_file: str):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt, *args):
            sys.stderr.write("proof-proxy: " + fmt % args + "\n")

        def _refuse(self, why: object) -> None:
            body = f"REFUSED (out of scope): {why}\n".encode()
            self.send_response(403)
            self.send_header("Content-Type", "text/plain")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_CONNECT(self):
            host, _, port = self.path.rpartition(":")
            try:
                Scope.load(scope_file).check_host(host.strip("[]"), int(port))
            except (ScopeError, ValueError) as exc:
                return self._refuse(exc)
            try:
                upstream = socket.create_connection((host.strip("[]"), int(port)), timeout=30)
            except OSError as exc:
                return self.send_error(502, f"cannot reach {self.path}: {exc}")
            self.send_response(200, "Connection established")
            self.end_headers()
            self.close_connection = True
            threading.Thread(target=_pipe, args=(upstream, self.connection), daemon=True).start()
            _pipe(self.connection, upstream)

        def _forward(self):
            try:
                host, port = Scope.load(scope_file).check_url(self.path)
            except ScopeError as exc:
                return self._refuse(exc)
            parts = urlsplit(self.path)
            if parts.scheme != "http":  # a real client sends https through CONNECT
                return self._refuse("send https through CONNECT")
            body = self.rfile.read(int(self.headers.get("Content-Length") or 0))
            headers = {k: v for k, v in self.headers.items() if k.lower() not in HOP_HEADERS}
            conn = http.client.HTTPConnection(host, port, timeout=30)
            try:
                conn.request(self.command, (parts.path or "/") + (f"?{parts.query}" if parts.query else ""),
                             body or None, headers)
                resp = conn.getresponse()
                data = resp.read()
            except OSError as exc:
                return self.send_error(502, f"cannot reach {host}:{port}: {exc}")
            finally:
                conn.close()
            self.send_response(resp.status, resp.reason)
            for k, v in resp.getheaders():
                if k.lower() not in HOP_HEADERS:
                    self.send_header(k, v)
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(data)

        do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = do_HEAD = do_OPTIONS = _forward

    return Handler


def serve(scope_file: str = "scope.yaml", port: int = 8888, host: str = "0.0.0.0") -> ThreadingHTTPServer:
    return ThreadingHTTPServer((host, port), make_handler(scope_file))


if __name__ == "__main__":
    args = sys.argv[1:]
    server = serve(args[0] if args else "scope.yaml", int(args[1]) if len(args) > 1 else 8888)
    print(f"proof-proxy listening on :{server.server_address[1]}", flush=True)
    server.serve_forever()
