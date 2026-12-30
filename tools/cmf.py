#!/usr/bin/env python3
"""Minimal CMF/Nothing control-channel client (RFCOMM). Reads only unless told otherwise."""
import json, select, socket, sys, time

def crc16(b):
    c = 0xFFFF
    for x in b:
        c ^= x
        for _ in range(8):
            c = (c >> 1) ^ 0xA001 if c & 1 else c >> 1
    return c

class Buds:
    def __init__(self, mac, channel=15):
        self.s = socket.socket(socket.AF_BLUETOOTH, socket.SOCK_STREAM, socket.BTPROTO_RFCOMM)
        self.s.settimeout(8)
        self.s.connect((mac, channel))
        self.buf, self.seq = b"", 0

    def send(self, cmd, payload=b""):
        self.seq = self.seq % 250 + 1
        p = bytes([0x55, 0x60, 0x01]) + cmd.to_bytes(2, "little") + len(payload).to_bytes(2, "little") + bytes([self.seq]) + payload
        self.s.send(p + crc16(p).to_bytes(2, "little"))
        return self.seq

    def frames(self, wait):
        end = time.time() + wait
        while (left := end - time.time()) > 0:
            if select.select([self.s], [], [], left)[0]:
                d = self.s.recv(4096)
                if not d:
                    raise ConnectionError("closed by buds")
                self.buf += d
            while True:
                i = self.buf.find(b"\x55")
                if i < 0 or len(self.buf) - i < 8:
                    break
                b = self.buf[i:]
                ctl = int.from_bytes(b[1:3], "little"); n = int.from_bytes(b[5:7], "little")
                total = 8 + n + (2 if ctl & 0x20 else 0)
                if len(b) < total:
                    break
                self.buf = b[total:]
                yield {"ctl": ctl, "cmd": int.from_bytes(b[3:5], "little"), "seq": b[7], "data": b[8:8 + n].hex()}

    def query(self, cmd, payload=b"", wait=0.25):
        seq, extra = self.send(cmd, payload), []
        for f in self.frames(wait):
            if f["cmd"] == cmd & 0x7FFF and f["seq"] == seq:
                return f, extra
            extra.append(f)
        return None, extra

if __name__ == "__main__":
    mac, out, *ranges = sys.argv[1:]
    b, res = Buds(mac), []
    try:
        for r in ranges:
            lo, _, hi = r.partition("-")
            for cmd in range(int(lo, 16), int(hi or lo, 16) + 1):
                f, extra = b.query(cmd)
                res.append({"req": f"{cmd:04x}", "reply": f, "extra": extra})
    finally:
        json.dump(res, open(out, "w"), indent=1)
    for r in res:
        if r["reply"] or r["extra"]:
            print(r["req"], r["reply"] and f"ctl={r['reply']['ctl']:04x} {r['reply']['data']}", *[f"+{e['cmd']:04x}:{e['data']}" for e in r["extra"]])
    print("no reply:", sum(not r["reply"] for r in res), "of", len(res))
