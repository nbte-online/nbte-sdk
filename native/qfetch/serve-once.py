#!/usr/bin/env python3
"""Serve one file to the next N TCP clients (pairs with qfetch in the guest). usage: serve-once.py FILE PORT [N]"""
import socket, sys
data = open(sys.argv[1], "rb").read()
srv = socket.socket(); srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("127.0.0.1", int(sys.argv[2]))); srv.listen(1); srv.settimeout(120)
for _ in range(int(sys.argv[3]) if len(sys.argv) > 3 else 1):
    c, _ = srv.accept(); c.sendall(data); c.close()
print(f"served {len(data)} bytes")
