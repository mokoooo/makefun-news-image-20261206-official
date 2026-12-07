# Revision note — final entry, news-image-20261206

Revision session (independent reviewer) — one genuine change to
`final-entry/main.py`. The committed `entry.png` was **not** changed:
SHA-256 `1185186a76b74c9294351a84a86ca217007b66bb33ba7914867f20a9479fcbf0`
(708,973 bytes, 1024×1024), verified unchanged after the edit.

## The change

`main.py` now verifies that the IDAT data actually **decodes**: the
concatenated IDAT payloads must decompress as one complete zlib stream
yielding exactly the raw scanlines of a 1024×1024 image of the declared
format. `main.py` after this edit:
SHA-256 `65cd5a33b1e1787d2fd066289e36907c7501a6304c8aec5b396e2d3dc17bafed`.

- `validate_png()` collects the IDAT payloads while walking the chunks,
  and the IHDR branch now also parses and validates the remaining IHDR
  fields the decodability check depends on: legal colour type and bit
  depth for that type, compression method 0, filter method 0,
  interlace method 0/1 (new module constants `_CHANNELS`,
  `_VALID_BIT_DEPTHS`).
- After the existing IEND check, the IDAT payloads are decompressed
  with `zlib.decompressobj()` under a bounded output cap (pixel bytes
  + one filter byte per scanline row, so a hostile stream cannot expand
  without bound). Rejected with a clean `ValidationError` (exit 1,
  nothing written) when: decompression errors, the stream ends early
  (`eof` false), there is trailing data after the stream end, or — for
  non-interlaced images — the decompressed byte count differs from
  `height * (1 + ceil(width * bits_per_pixel / 8))`.
- Module docstring and `README.md` ("How the entry works", step 2)
  updated to describe the new check. No other logic was touched; the
  builder session's structure is intact.

## Why it is genuine

Before this change, every validation was chunk-level: signature, size,
per-chunk CRC-32, IHDR dimensions, IDAT presence, IEND last. A CRC
only proves the chunk bytes survived intact — it says nothing about
whether the image data itself decodes. This was demonstrated, not
assumed: a test PNG was built from the real `entry.png` with 64 bytes
of the first IDAT payload flipped and all CRCs recomputed, so every
pre-existing check passed. The **unrevised** `main.py` exited 0 and
published it, while `zlib.decompress` on its IDAT data fails outright
("incorrect header check"). The published file would have been
undecodable by any PNG viewer or grader, yet the program reported
success. That failure mode is now closed: the same corrupt file is
rejected with `IDAT data does not decompress: Error -3 ... incorrect
header check`, exit 1, nothing written.

## Verification (this session)

- Success case, run twice:
  `MAKEFUN_OUTPUT_DIR=/tmp/final1206-rev-scratch python3 main.py`
  exited 0 both times; both outputs byte-identical to the committed
  `entry.png` (SHA-256 `1185186a…fcbf0`).
- Negative, 512×512 PNG as input: rejected
  (`image is 512x512, expected 1024x1024`), exit 1, nothing written.
- Negative, CRC-valid but zlib-corrupt IDAT (the demonstrated gap):
  now rejected, exit 1, nothing written.
- Negative, truncated zlib stream with valid CRCs: rejected
  (`IDAT zlib stream is truncated`), exit 1, nothing written.
- Negative, valid PNG whose decompressed data holds 1025 scanline
  rows: rejected (`decompressed image data is 3149825 bytes,
  expected 3146752`), exit 1, nothing written.
- Positive control, interlaced 1024×1024 PNG (all-zero pixels):
  accepted, exit 0 — the new code does not falsely reject the
  interlace path, which skips only the exact-length check.
- Kit pre-flight re-run after the edit:
  `kit_preflight.py --kit .../kits-survey/news-image-20261206/news-image-20261206-kit --repo .../final-entry --run`
  → **FAIL 0 / WARN 4 / INFO 8 — "OK to proceed"** (same WARN/INFO
  counts as before the edit; dynamic stages `run.foreign_output` and
  `run.deterministic` both INFO/pass).
