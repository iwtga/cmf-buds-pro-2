# Gestures & the case smart dial (B187)

Read with `0xC018` (reply `0x4018`), written with `0xF003`. Verified on B187 fw 1.0.1.74.

## Map format
`count(1) | record[count]`, each record 4 bytes: `device, button, gesture, action`.

A single write to `0xF003` takes one 5-byte record `01 | device button gesture action`
and updates just that slot; the device ACKs with `0x7003`. Read back `0xC018` to confirm
(an ACK alone does not prove the firmware honours it — see the dial note below).

### device
`0x02` left bud · `0x03` right bud · `0x04` case

### gesture
`0x01` single · `0x02` double · `0x03` triple · `0x07` press-and-hold ·
`0x09` double-press-and-hold · `0x0a` rotate (case dial)

### action
`0x01` no-action · `0x02` play/pause · `0x08` skip-back · `0x09` skip-forward ·
`0x0b` voice assistant · `0x11` game mode · `0x12` volume-up · `0x13` volume-down ·
`0x16` noise-control cycle · `0x17` volume-control (rotate) ·
`0x1f` host trigger (emits `0xE014` to the connected host — for taps/holds only)

## Factory map (this pair)
```
0f
02 01 02 09   L  double     skip-forward
02 01 03 08   L  triple     skip-back
02 01 07 16   L  hold       noise-control
02 01 09 01   L  dbl-hold   no-action
03 01 02 09   R  double     skip-forward
03 01 03 08   R  triple     skip-back
03 01 07 16   R  hold       noise-control
03 01 09 01   R  dbl-hold   no-action
04 01 01 02   case single   play/pause
04 01 02 09   case double   skip-forward
04 09 02 19   case (btn 9) double  0x19
04 01 03 01   case triple   no-action
04 09 03 01   case (btn 9) triple  no-action
04 01 07 0a   case hold     0x0a
04 01 0a 17   case rotate   volume-control
```

## The case smart dial — what the host can and cannot see

The case dial relays through the connected buds, so a host does see its effects.

- **Rotation → volume only.** Turning the dial changes **AVRCP absolute-volume** on the
  host (confirmed: it moves system volume on a paired Linux laptop). Remapping the
  `rotate` slot to a host-trigger action (`0x1f`) is accepted and stored, but the firmware
  never turns rotation into a host event — no `0xE014`, no vendor frame on the control
  channel. So to react to the dial, watch AVRCP / system volume, not this protocol.
  (Reproduced here; consistent with VesselWave/nothing-x's hardware test.)
- **Host triggers (`0xE014`) — partially open.** VesselWave/nothing-x reported that a
  *bud double-press-and-hold* mapped to `0x1f` emits `0xE014` to the host. Remapping the
  **case single-press** to `0x1f` from a bare SPP client here was accepted (`0x7003` ACK)
  but produced no `0xE014` while pressing. So host-trigger delivery seems to need either a
  hold-type gesture or an enable/capability handshake the official app performs — not just
  the remap. Documented as open; contributions welcome if you find the enable step.
