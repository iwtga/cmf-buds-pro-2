# Firmware — source, versions, and flashing status

## Direct download (no app, no account)
The official OTA images are served from Nothing's CDN with **unauthenticated** URLs,
indexed by the community [`spike0en/nothing_archive`](https://github.com/spike0en/nothing_archive)
accessories data. Both CMF Buds Pro 2 hardware revisions:

| Revision | Latest ver | SoC | OTA image |
|----------|-----------|-----|-----------|
| **B187** | `1.0.1.74` | **BES2710IHC** | `…/ota/1770728924357NT_24253_BES2710IHC_6Z_V1.0.1.74_260202_ota.bin.converted.bin` |
| **B172** | `0.0.8.8`  | **BES2600Z**  | `…/ota/1772015695725JX195_20_NT_23272_BES2600Z_6X_V0.0.8.8_202602021600_ota.bin.converted.bin` |

Host: `https://d1zc89dd4u2mk2.cloudfront.net`. Both changelogs read "Fixed the GFPS bug."

**The two revisions are different silicon** (BES2710IHC vs BES2600Z), not just different
firmware — images are not interchangeable between them.

## Integrity
The B187 image downloaded from the CDN is **byte-for-byte identical** to the copy analysed
here and to the hash independently published by `VesselWave/nothing-x`:

```
sha256  53573bd9e3a1bf6d65b7bed1e121bacb46cacfcd0036a2484bf33e0b3ce44f3b   (1,196,218 bytes)
```

## Container format
BES OTA container: `FF FF FF FF` magic, length-prefixed LZMA-Alone streams, ASCII footer
`CRC32_OF_IMAGE=0x… NT_MODE_ID=0x87b1`. The **app image is CRC32-gated**; the RSA/SHA-256
signature path in the firmware guards only Dirac DAR audio blobs, not the main image.

## Flashing status: SOLVED — flash without the official app
- **Obtaining firmware: solved** (above). No dependency on the app pushing an update.
- **Flashing without the official app: solved.** The B187 OTA was flashed end-to-end over
  Bluetooth from Linux, no vendor app, and the buds rebooted into the image and reconnected.
  Tool: **[`besflash`](https://github.com/iwtga/besflash)** — an open, cross-platform,
  profile-driven BES flasher (the `cmf-buds-pro-2` profile is verified on hardware).

  ```bash
  besflash flash cmf-buds-pro-2 <MAC> --image B187-1.0.1.74.bin --dry-run   # read-only check
  besflash flash cmf-buds-pro-2 <MAC> --image B187-1.0.1.74.bin --yes       # flash (docked, fresh boot)
  ```

### Verified flashing parameters (B187 / BES2710IHC)
- BESOTA RFCOMM channel **13**; protocol **V1**, MTU 669 → 653-byte chunks, per-chunk `0x8B` ack.
- `OTA_BOOT` flash offset **0x18000** (matches the SDK `__APP_IMAGE_FLASH_OFFSET__`).
- **No mid-stream CRC checkpoints**: stream the whole image uninterrupted with a single final
  `0x82` checkpoint before apply. A mid-stream checkpoint makes the device reject the next data
  with `0x84 0x03` after ~6 chunks. (This was the blocker; `besota`'s every-32-chunks cadence
  fails here.)
- Flash while **docked in the case and freshly powered on**.
- Full wire protocol: [besflash/docs/PROTOCOL.md](https://github.com/iwtga/besflash/blob/main/docs/PROTOCOL.md).
  Findings also contributed upstream to besota (issue #4).
