"""Deliver the finished front page to the grader's output directory.

The picture -- one newspaper page summing up the world news of Sunday
6 December 2026 -- is already finished and committed in this repository
as ``entry.png``. This is an INTERIM prototype: the edition is a midday
snapshot (closes 02:45 UTC) built from nine verified stories, and the
final entry for the competition will be rebuilt from a full-day
re-collection after the day ends. This program draws nothing and
changes nothing. It only confirms that the committed picture is a
complete, genuine PNG inside the size limit and exactly
1024x1024 -- signature, a well-formed chunk sequence with every
CRC checked, its IHDR dimensions read and checked, and nothing
after the final chunk -- then lays its exact bytes down as ``entry.png`` in the
grader's output directory and reads the copy back to prove it matches
the original byte for byte.

No network, no randomness, no clock: repeated runs produce identical
output. Python 3, standard library only.
"""

import os
import struct
import sys
import zlib
from pathlib import Path

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1_048_576
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
PICTURE_NAME = "entry.png"
OUTPUT_MODE = 0o644


def abort(message):
    """Report a named failure on stderr and stop with a non-zero exit."""
    print(f"error: {message}", file=sys.stderr)
    raise SystemExit(1)


def check_png_structure(blob):
    """Walk the PNG chunk list and verify it is whole and well-formed.

    Every chunk's stored CRC is compared with the computed one, the
    first chunk must be IHDR and its dimensions must be exactly
    1024x1024, at least one IDAT must appear, IEND must
    be last, and the file must end exactly at the end of IEND.
    """
    pos = len(PNG_SIGNATURE)
    first_chunk = True
    saw_idat = False
    saw_iend = False
    while pos < len(blob):
        if pos + 8 > len(blob):
            abort("committed picture is truncated inside a chunk header")
        length = struct.unpack(">I", blob[pos:pos + 4])[0]
        kind = blob[pos + 4:pos + 8]
        data_end = pos + 8 + length
        if data_end + 4 > len(blob):
            abort(
                "committed picture is truncated inside a "
                f"{kind.decode('latin-1')} chunk"
            )
        stored = struct.unpack(">I", blob[data_end:data_end + 4])[0]
        actual = zlib.crc32(blob[pos + 4:data_end]) & 0xFFFFFFFF
        if stored != actual:
            abort(
                "committed picture has a bad CRC in its "
                f"{kind.decode('latin-1')} chunk"
            )
        if first_chunk and kind != b"IHDR":
            abort("committed picture does not start with an IHDR chunk")
        if first_chunk:
            if length != 13:
                abort("committed picture has a malformed IHDR chunk")
            width, height = struct.unpack(
                ">II", blob[pos + 8:pos + 16]
            )
            if (width, height) != (EXPECTED_WIDTH, EXPECTED_HEIGHT):
                abort(
                    f"committed picture is {width}x{height}, "
                    f"not the required {EXPECTED_WIDTH}x{EXPECTED_HEIGHT}"
                )
        first_chunk = False
        if kind == b"IDAT":
            saw_idat = True
        if kind == b"IEND":
            saw_iend = True
            if data_end + 4 != len(blob):
                abort("committed picture has trailing bytes after IEND")
            break
        pos = data_end + 4
    if not saw_iend:
        abort("committed picture has no IEND chunk")
    if not saw_idat:
        abort("committed picture has no IDAT chunk")


def load_picture(repo_dir):
    """Read the picture shipped in this repository and sanity-check it."""
    picture = repo_dir / PICTURE_NAME
    try:
        blob = picture.read_bytes()
    except FileNotFoundError:
        abort(f"committed picture {picture} is missing from the repository")
    except OSError as exc:
        abort(f"could not read committed picture {picture}: {exc}")
    if not blob.startswith(PNG_SIGNATURE):
        abort("committed picture is not a PNG file (bad signature)")
    if len(blob) > MAX_BYTES:
        abort(
            f"committed picture is {len(blob)} bytes, "
            f"over the {MAX_BYTES}-byte limit"
        )
    check_png_structure(blob)
    return blob


def locate_picture():
    """Find the committed picture.

    ``MAKEFUN_INPUT_DIR`` may point at a directory holding ``entry.png``;
    otherwise the picture sits next to this file in the repository.
    """
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR")
    if input_dir:
        candidate = Path(input_dir) / PICTURE_NAME
        if candidate.is_file():
            return candidate
    return Path(__file__).resolve().parent / PICTURE_NAME


def resolve_output_dir():
    """Find the grader's output directory and make sure it exists."""
    chosen = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    folder = Path(chosen)
    try:
        folder.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        abort(f"could not create output directory {folder}: {exc}")
    return folder


def deliver(blob, folder):
    """Write the picture atomically, then make it world-readable.

    A staging file plus rename means a partial output can never be
    graded as the entry.
    """
    target = folder / PICTURE_NAME
    staging = folder / (PICTURE_NAME + ".staging")
    try:
        with open(staging, "wb") as handle:
            handle.write(blob)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(staging, target)
    except OSError as exc:
        try:
            staging.unlink(missing_ok=True)
        except OSError:
            pass
        abort(f"could not write output picture {target}: {exc}")
    try:
        os.chmod(target, OUTPUT_MODE)
    except OSError as exc:
        abort(f"could not set permissions on output picture {target}: {exc}")
    return target


def confirm_copy(blob, target):
    """Read the delivered picture back and compare it with the original."""
    try:
        delivered = target.read_bytes()
    except OSError as exc:
        abort(f"could not read back output picture {target}: {exc}")
    if delivered != blob:
        abort("output picture does not match the committed picture")


def main():
    picture_path = locate_picture()
    repo_dir = picture_path.parent
    blob = load_picture(repo_dir)
    folder = resolve_output_dir()
    target = deliver(blob, folder)
    confirm_copy(blob, target)
    print(f"wrote {target} ({len(blob)} bytes)")


if __name__ == "__main__":
    main()
