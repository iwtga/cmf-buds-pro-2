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

## Flashing status (honest)
- **Obtaining firmware: solved** (above). No dependency on the app pushing an update.
- **Flashing it without the official app: not yet open.** The Nothing app's Bluetooth OTA
  engine does the transfer; its wire protocol is not publicly documented (the one public
  custom-flash, VesselWave's, drove the app itself rather than reimplementing the protocol).
  The generic BES flasher [`besota`](https://github.com/nnonickreal/besota) could work —
  it's the same BES2700 family it already supports for the Nothing Headphone (1) — but it
  needs the correct `OTA_BOOT` flash offset, and on this firmware that offset is **computed
  at runtime** from a boot-info record (magic `0x5a5a5a5a`), not stored as a static constant,
  so it can't be read safely out of the image. Tracking: besota issue #4.
