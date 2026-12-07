[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# The World in One Day — Sunday 6 December 2026

This is the final, full-day edition for Sunday 6 December 2026 (UTC). One
1024×1024 image holds **16 verified stories from 8 regions** covering the
complete UTC day — 6 December 2026, 00:00 to 24:00 UTC — re-collected and
re-verified after the day ended, so no story is a midday snapshot and
nothing is padded to fill the page.

Every depicted claim was checked against at least two independent sources
(syndicated copies of the same wire count as one source). Each story
carries a verification badge:

- **CONFIRMED** — the key facts are confirmed by official or primary
  sources.
- **REPORTED** — reported by credible outlets, with no official
  confirmation published at collection time.
- **CLAIM** — attributed to a single claimant and not independently
  confirmed.

## The 16 stories

1. **[CONFIRMED] Hostages murdered as Pakistan mine siege ends; 8 killed, all 7 gunmen dead** — South Asia / Society
2. **[REPORTED] Ukrainian missiles, drones reportedly hit Russian chemical plant in Tver region** — Europe / Politics & diplomacy
3. **[REPORTED] CIA chief: US needs no Iran deal; blockade to end Tehran's oil income** — North America / Politics & diplomacy
4. **[REPORTED] Eisenkot forms emergency government to oust Netanyahu; Knesset vote within days** — Middle East / Politics & diplomacy
5. **[CONFIRMED] Thousands march across Brooklyn Bridge for slain chef Jacky Liang** — North America / Society
6. **[CONFIRMED] Barrow wins third term as Gambia president with about 39% of the vote** — Africa / Politics & diplomacy
7. **[REPORTED] Man shot by ICE in San Antonio now critical but stable, rights group says** — North America / Society
8. **[REPORTED] Bitcoin rebounds toward $47,000 after plunge below $42,000** — Global / Economy
9. **[CONFIRMED] Niemann wins Australian Open in playoff over Hisatsune** — Oceania / Culture & sport
10. **[CONFIRMED] Schumer says he will retire, not seek reelection in 2028** — North America / Politics & diplomacy
11. **[REPORTED] Ukraine destroyed 29 Russian warplanes in 2026, Zelensky says** — Europe / Politics & diplomacy
12. **[CLAIM] Pro-Ukrainian partisans cut power to Russian military base in Crimea, group claims** — Europe / Politics & diplomacy
13. **[CONFIRMED] Golf-ball-sized hail batters Jeju Island, smashing car windows and tangerine crops** — East Asia / Society
14. **[CONFIRMED] Record December rain hits northern Kyushu; landslide warnings issued** — East Asia / Society
15. **[CONFIRMED] Australia marks Bondi attack, almost a year on, as thousands gather** — Oceania / Society
16. **[REPORTED] Sudan's army says it destroyed a cargo plane at RSF-held Nyala airport** — Africa / Politics & diplomacy

Badge totals: 8 CONFIRMED, 7 REPORTED, 1 CLAIM.

## How the entry works

The image is pre-rendered and committed as `entry.png` (1024×1024,
708,973 bytes). `main.py` does not render or fetch anything: it validates
the committed image and publishes its exact bytes.

1. **Locate** — `main.py` looks for `entry.png` in `$MAKEFUN_INPUT_DIR`
   (default `.`) first, then beside the program itself, so it still works
   when a grading sandbox stages an empty input directory.
2. **Validate, before writing anything** — the PNG 8-byte signature, a
   1,048,576-byte size cap, the CRC-32 of every chunk (type + data), an
   IHDR first chunk of exactly 13 bytes declaring 1024×1024 with a
   legal bit depth, colour type, compression method (0), filter method
   (0) and interlace method (0/1), at least one IDAT chunk, and IEND as
   the last chunk with nothing after it. CRCs only prove the chunk
   bytes survived intact, so validation goes one step further: the
   concatenated IDAT data must decompress as one complete zlib stream
   yielding exactly the raw scanlines of a 1024×1024 image of the
   declared format (a truncated stream, trailing data after the stream,
   or the wrong number of decompressed bytes all fail). Any failure
   prints a clear error to stderr, exits non-zero, and writes nothing.
3. **Publish atomically** — the bytes go to a staging file in
   `$MAKEFUN_OUTPUT_DIR` (default `/output`), the staging file is chmodded
   0644, and it is renamed into place as `entry.png`. The published file
   is then read back and must be byte-identical to the committed image.
4. **Report** — on success it prints the file name, dimensions, and byte
   count.

Standard library only. No network, no clock, no randomness: repeated runs
produce identical output.
