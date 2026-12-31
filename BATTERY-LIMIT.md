# Hidden battery charge limit

The stock firmware of the CMF Buds Pro 2 (**B187, 1.0.1.74**) contains a charge limiter that is
switched off by default. It is controlled by a factory text command on the normal settings channel
(RFCOMM 15), with no framing or checksum:

| Send (end with CR LF) | Reply | Meaning |
|---|---|---|
| `NT^BATSOCLIM?` | `^BATSOCLIM:0,0,0` `OK` | read: enabled, upper %, lower % |
| `NT^BATSOCLIM=1,80,75` | `OK` | stop charging at 80 % |
| `NT^BATSOCLIM=0,100,100` | `OK` | turn it off |

The firmware accepts an upper level of 30 to 100, and a lower level no higher than the upper one.
Anything else disables the limit.

```bash
python3 tools/batlimit.py <MAC>          # read
python3 tools/batlimit.py <MAC> 80 75    # limit to 80 %
python3 tools/batlimit.py <MAC> off
```

## What has been tested

| | Status |
|---|---|
| Reading and setting the limit | Works on hardware |
| Setting stays while Bluetooth is connected | Yes |
| Setting after a Bluetooth reconnect | **Switched off** (`1,80,75` becomes `0,80,75`), so set it again each time |
| Charging actually stops at the limit | **Not tested yet**; read from the disassembly only |
| The turn-off command | Not tested yet; follows from the parser |
| B172 (BES2600Z) or other models | Unknown |

From the disassembly, the buds may report 100 % once they reach the limit. The lower level may not
affect when charging resumes.

A firmware mod that stops the reset is being prepared in
[besflash](https://github.com/iwtga/besflash). It has not been tested on hardware.

## Caution

This is an undocumented factory interface. It also has commands that write the serial number and
control power, so don't send `NT^...=` commands you have not looked up.

## Where it is in the firmware

Offsets in the unpacked image, base `0x2c010000`: command table `0x138250`, parser `0x41c40`,
read `0x3d7cc`, set `0x414c4`, limiter check `0x35054`, resets on connect `0x37308` and `0x37a00`.
