#!/usr/bin/env python3
"""Read or set the hidden charge limit on CMF Buds Pro 2 (B187, firmware 1.0.1.74).

    batlimit.py <mac>              read
    batlimit.py <mac> 80 75        stop charging at 80 %, lower level 75 %
    batlimit.py <mac> off          turn it off

Uses the factory command NT^BATSOCLIM. Sends nothing else.
"""
import select
import socket
import sys
import time


def ask(sock, text, wait=2.0):
    sock.send(text.encode() + b"\r\n")
    out, end = b"", time.time() + wait
    while (left := end - time.time()) > 0 and select.select([sock], [], [], left)[0]:
        data = sock.recv(1024)
        if not data:
            break
        out += data
        if out.rstrip().endswith((b"OK", b"ERROR")):
            break
    return " ".join(out.decode("ascii", "replace").split())


def main(argv):
    if len(argv) not in (2, 3, 4):
        sys.exit(__doc__)
    cmd = None
    if len(argv) == 3:
        if argv[2] != "off":
            sys.exit(__doc__)
        cmd = "NT^BATSOCLIM=0,100,100"
    elif len(argv) == 4:
        upper, lower = int(argv[2]), int(argv[3])
        if not 30 <= lower <= upper <= 100:
            sys.exit("need 30 <= lower <= upper <= 100")
        cmd = f"NT^BATSOCLIM=1,{upper},{lower}"
    with socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM) as s:
        s.settimeout(8)
        s.connect((argv[1], 15))
        if cmd:
            print("set: ", ask(s, cmd))
        print("read:", ask(s, "NT^BATSOCLIM?"))


if __name__ == "__main__":
    main(sys.argv)
