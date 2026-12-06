[![make.fun · news-image-20261206](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206?utm_source=github&utm_medium=readme&utm_campaign=news-image-20261206)

# The World in One Day — Sunday 6 December 2026 (Interim Prototype)

This repository holds a single image: a one-page newspaper front page that sums up the world news of Sunday 6 December 2026.

**This is an interim prototype, not the final entry.** The edition is a midday snapshot (closes 02:45 UTC) built from nine verified stories; the final image will be rebuilt from a full-day re-collection after the day ends. The page itself says so in its DATE CHECK note: the deadline (15:35 UTC) falls before the UTC day ends, so stories from later in the day are not in this edition.

## The nine stories

- **Pakistan — hostages murdered as mine siege ends.** Eight killed at Barrick's Reko Diq copper-gold mine, all seven gunmen dead, more than 1,000 employees evacuated. (CONFIRMED)
- **Russia — Ukraine hits chemical plant.** Ukrainian missiles and drones reportedly struck the Redkino Experimental Plant in Tver region; at least 10 explosions reported. (REPORTED)
- **United States — CIA chief: no Iran deal needed.** Director Ratcliffe says the US needs no Iran deal and a blockade will end Tehran's oil income. (REPORTED)
- **Israel — Eisenkot races deadline to form government.** Eisenkot races the Dec 6 deadline to form an Israeli government; the outcome is not yet known. (REPORTED)
- **United States — thousands march for slain chef Jacky Liang.** Thousands march across the Brooklyn Bridge for the slain chef. (CONFIRMED)
- **The Gambia — Barrow leads early count.** Early results put President Barrow ahead as results trickle in; the official result is expected Sunday night. (REPORTED)
- **United States — man shot by ICE now critical but stable.** A man shot by ICE in San Antonio is critical but stable, a rights group says. (REPORTED)
- **Global markets — Bitcoin steadies near $43,000.** Bitcoin steadies near $43,000 after plunging below $42,000; quoted at $43,380 in early Dec 6 trading. (REPORTED)
- **Australia — Niemann leads Australian Open.** Niemann takes a four-shot lead into the Australian Open final round. (CONFIRMED)

Every depicted claim was verified against at least two independent sources where the claim allows it; each story card carries a CONFIRMED or REPORTED badge, and unconfirmed or still-developing items are labelled as such.

## How the entry works

`entry.png` is the finished front page, committed in this repository. `main.py` (Python 3, standard library only) does the delivery: it first checks that the committed image really is a PNG and within the size limit, and that its IHDR dimensions are exactly 1024x1024, then copies its exact bytes to `entry.png` in the output directory (`$MAKEFUN_OUTPUT_DIR`, or `/output` by default). The copy is written to a staging file and renamed into place so a partial output can never be graded, then set world-readable and read back to confirm it matches the committed image byte for byte. It makes no network calls and uses no randomness or clock, so repeated runs produce identical output.
