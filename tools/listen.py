#!/usr/bin/env python3
"""Open an RFCOMM channel and only listen (sends nothing)."""
import socket, sys, time
mac, ch, secs = sys.argv[1], int(sys.argv[2]), float(sys.argv[3])
s = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM); s.settimeout(6)
try:
    s.connect((mac, ch)); print(ch, "connected")
    end = time.time() + secs
    while time.time() < end:
        s.settimeout(max(0.1, end - time.time()))
        try: d = s.recv(4096)
        except TimeoutError: break
        if not d: print(ch, "closed by peer"); break
        print(ch, d.hex(), d[:200])
except OSError as e: print(ch, "error", e)
