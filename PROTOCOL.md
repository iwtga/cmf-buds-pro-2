# CMF Buds Pro 2 (B187) control protocol — hardware-verified

Firmware `1.0.1.74`, channel 15 (`aeac4a03-…`). Frame and CRC: see ../NOTES.md.
Payloads below are live reads from one pair; identity-bearing blobs are withheld.

## Supported reads (0xC0xx) — 22 commands
| Cmd | Reply | Meaning | Live payload / decode |
|-----|-------|---------|-----------------------|
| C001 | 4001 | Protocol version | `1.0.1` |
| C006 | 4006 | Serial / config blob | 158 B, contains serial — withheld |
| C007 | 4007 | Battery | `02 02 5a / 03 5f` → L=0x5a(90%), R=0x5f(95%); `(id,level)`, id 02=L 03=R 04=case, bit7=charging |
| C008 | 4008 | unknown (3 B) | `02 05 13` |
| C00A | 400A | Earphone/wear status | `03 02 84 03 84 04 00` |
| C00C | 400C | unknown (1 B) | `02` |
| C00D | 400D | fit-test / feature id | `46 6b 32 00` |
| C00E | 400E | in-ear + feature map | `0e 01 00 02 00 03 01 07 01 09 01 0a 00 …` (tlv: id,enabled) |
| C018 | 4018 | gestures config | 61 B, 15 slots of `device,button,gesture,action` |
| C01B | 401B | device name (ASCII) | `CMF Buds Pro 2` |
| C01C | 401C | model id | `87 b1` → **B187** (LE) |
| C01E | 401E | ANC state | `01 02 → 01` groups: `[grp,val,00]`, grp1=mode, grp2=level-to-restore |
| C01F | 401F | EQ preset | `06` = Custom (00=Dirac 01=Rock 02=Electronic 03=Pop 04=Vocals 05=Classical 06=Custom) |
| C027 | 4027 | dual connection | `01` = on |
| C028 | 4028 | dual-conn device list | 66 B, contains paired MACs — withheld |
| C029 | 4029 | LDAC / HQ audio | `00` = off |
| C041 | 4041 | low-latency mode | `02` (1=on 2=off) |
| C042 | 4042 | firmware version | `1.0.1.74` |
| C044 | 4044 | **custom EQ (3-band)** | see below |
| C04C | 404C | advanced/graphic EQ | empty → **unsupported on B187** |
| C04E | 404E | enhanced bass | `00 0a` (enabled, level) |
| C04F | 404F | spatial audio | `01` = on |
| C050 | 4050 | listening mode | `06` |

Notably unsupported (empty reply) on B187: personalized ANC (C020), Mimi (C022–C025),
advanced custom-EQ mode/values (C06C/C06D), scenario mode (C071). These exist on other
Nothing/CMF models but not here.

## Write commands (from app RE; cross-referenced, not all re-verified here)
`F001` set-protocol, `F003` gestures, `F004` in-ear, `F00A` UTC time, `F00F` ANC,
`F010`/`F01D` EQ preset (listening-mode variant), `F041` custom EQ, `F040` low-latency,
`F051` enhanced bass, `F052` spatial, `F01A` dual-connection, `F01C` LDAC, `F002` find.

## Custom EQ (0xC044 / 0xF041) — decoded
**3-band parametric EQ only** (no graphic/8-band mode exists in B187 firmware).

Layout: `band_count(1) | ref_gain(4) | 01 | band[3]` then 8 B of zero trailer.
Each band is 13 B: `gain(4) freq(4) Q(4) filter_type(1)`.
Floats are stored little-endian but decoded byte-reversed as big-endian IEEE-754, with a
sign-magnitude quirk (a value whose reversed first 3 bytes are 0 and top bit of the 4th is
set is negated). Gain clamped to ±6 dB. Fixed bands:

| Band | Freq | Q | role |
|------|------|---|------|
| 0 | 980 Hz | 0.66 | Mid |
| 1 | 3500 Hz | 1.00 | Treble |
| 2 | 140 Hz | 0.80 | Bass |

Example live read `03 0000c0c0 01 …`: Mid 0, Treble +6, Bass −6 dB.
