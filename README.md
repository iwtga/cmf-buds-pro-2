# CMF Buds Pro 2 — Bluetooth control protocol (B187)

Hardware-verified reverse-engineering notes and a tiny read-only client for the
**CMF Buds Pro 2** true-wireless earbuds, **B187 hardware revision**, firmware `1.0.1.74`.

The CMF Buds Pro 2 ships in two hardware revisions sold under the same name — **B172**
and **B187** — and their firmware is not interchangeable. Everything here was captured
from a B187 pair; see [`PROTOCOL.md`](PROTOCOL.md) for the full command map.

- [`BATTERY-LIMIT.md`](BATTERY-LIMIT.md): a hidden battery charge limit in the stock firmware, and how to set it
- [`FIRMWARE.md`](FIRMWARE.md): getting, flashing and modding the firmware with [besflash](https://github.com/iwtga/besflash)

- **SoC:** Bestechnic **best1306p** (BT vendor id `0x02B0`).
- **Transport:** Bluetooth Classic SPP/RFCOMM, control service `aeac4a03-dff5-498f-843a-34487cf133eb`.
- **Frame:** `55 60 01 | cmd(2 LE) | len(2 LE) | seq | payload | crc16(2 LE)`,
  CRC-16/ARC; reply command = request `& 0x7FFF`; unsolicited pushes use `0xE0xx`.

This complements the existing desktop/app projects (BudsLink, nothing-windows-ui,
ear-web, nada, Gadgetbridge) by giving one clean, B187-specific, hardware-verified
command reference. Corrections and additions welcome.

## Tools (read-only)

Linux, Python 3, a paired+connected pair. These only *read* unless you explicitly
pass write commands.

```sh
# dump every supported read and its live payload
python3 tools/cmf.py <bt-addr> out.json c001 c007 c042 c044 c01e

# sweep a command range (empty payload = not a real read on this firmware)
python3 tools/cmf.py <bt-addr> sweep.json c000-c0ff

# passively listen on an RFCOMM channel (sends nothing)
python3 tools/listen.py <bt-addr> 15 10
```

`tools/eqtest.mjs` replays a captured `0xC044` custom-EQ payload through the decode
logic used by [BudsLink](https://github.com/maniacx/BudsLink) to show the 3-band values.

## Scope & safety

- Read commands and the documented settings writes are safe and reversible.
- **Not** covered here: the `BESOTA` firmware channel (RFCOMM 13). Writing firmware can
  brick the device and has no verified recovery path on B187 without UART access.

## License

[CC0-1.0](LICENSE) — public domain. No warranty. Not affiliated with Nothing / CMF.
Verified on one pair; your unit (especially a B172) may differ.
