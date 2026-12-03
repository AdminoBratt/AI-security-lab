"""Runs one proof script with the scope guard built into Python's networking.

    tools.run_python calls it as:
    python -I agent/proof_guard.py <scope.json> <script.py>

Before the script starts, every network lookup and connection is checked against the scope,
and starting other programs (curl, a shell) is blocked, so the script can't go around the guard.
shortcut: a script can still bypass these Python-level checks (one line: _socket.socket.connect(s, addr),
or ctypes); the operator's approval of each script and the sandbox network are the locks behind it.
Move to a network namespace or a proxy-only container before scripts ever run without approval (M8).
"""

import ipaddress
import json
import os
import runpy
import socket
import subprocess
import sys


def main(scope_file: str, script: str) -> None:
    with open(scope_file, encoding="utf-8") as fh:
        targets = json.load(fh)  # [{"host"|"cidr": ..., "ports": [...]}]
    allowed_ips: set[tuple[str, int]] = set()
    real_getaddrinfo, real_connect = socket.getaddrinfo, socket.socket.connect

    def port_ok(t: dict, port: int) -> bool:
        return not t["ports"] or port in t["ports"]

    def in_cidr(ip: str, port: int) -> bool:
        try:
            addr = ipaddress.ip_address(ip)
        except ValueError:
            return False
        return any("cidr" in t and addr in ipaddress.ip_network(t["cidr"]) and port_ok(t, port) for t in targets)

    def getaddrinfo(host, port, *args, **kwargs):
        host_s = str(host).rstrip(".").lower()
        port_i = int(port or 0)
        if not (any(t.get("host", "").lower() == host_s and port_ok(t, port_i) for t in targets)
                or in_cidr(host_s, port_i)):
            raise PermissionError(f"REFUSED (out of scope): {host}:{port}")
        infos = real_getaddrinfo(host, port, *args, **kwargs)
        allowed_ips.update((info[4][0], port_i) for info in infos)
        return infos

    def connect(sock, address):
        if sock.family in (socket.AF_INET, socket.AF_INET6):
            ip, port = address[0], int(address[1])
            if (ip, port) not in allowed_ips and not in_cidr(ip, port):
                raise PermissionError(f"REFUSED (out of scope): {ip}:{port}")
        elif sock.family != getattr(socket, "AF_UNIX", None):
            raise PermissionError("REFUSED: only TCP/IP connections to in-scope targets are allowed")
        return real_connect(sock, address)

    def blocked(*args, **kwargs):
        raise PermissionError("REFUSED: proof scripts may not start other programs")

    socket.getaddrinfo = getaddrinfo
    socket.socket.connect = connect
    socket.socket.connect_ex = lambda sock, address: connect(sock, address) or 0
    subprocess.Popen = blocked  # also covers subprocess.run / check_output
    for name in ("system", "popen", "execv", "execve", "execvp", "execvpe", "execl", "execle", "execlp",
                 "execlpe", "spawnv", "spawnve", "spawnvp", "spawnvpe", "posix_spawn", "posix_spawnp", "fork"):
        if hasattr(os, name):
            setattr(os, name, blocked)
    runpy.run_path(script, run_name="__main__")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
