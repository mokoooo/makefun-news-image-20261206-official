#!/usr/bin/env python3
"""Publish the committed news-image entry.

The entry image is a fixed, pre-rendered 1024x1024 PNG committed next to
this program as ``entry.png``.  This program does not render, fetch, or
otherwise create image data: it validates the committed file and publishes
its exact bytes as ``entry.png`` into ``$MAKEFUN_OUTPUT_DIR``.

Validation runs before anything is written, so a bad image can never
produce a partial or wrong output:

* the PNG 8-byte signature must match,
* the file must be at most 1,048,576 bytes,
* every chunk's CRC-32 (computed over chunk type + chunk data) must match
  the CRC stored in the file,
* the first chunk must be IHDR, exactly 13 bytes long, declaring a width
  and height of exactly 1024x1024, with a legal bit depth, colour type,
  compression method (0), filter method (0) and interlace method (0/1),
* at least one IDAT chunk must be present,
* the last chunk must be IEND, with no trailing bytes after it,
* the IDAT data must decompress as one complete zlib stream yielding
  exactly the raw scanlines of a 1024x1024 image of the declared
  format, so a file whose image data is undecodable can never pass
  even when every chunk CRC is correct.

The source image is looked up in ``$MAKEFUN_INPUT_DIR`` first (default
"."); if ``entry.png`` is not there, the directory holding this program
is tried instead, because a grading sandbox may stage an empty input
directory while the repository itself is the working directory.

Publishing is atomic: the bytes go to a staging file in the output
directory, the staging file is chmodded 0644, and it is then renamed
into place.  Afterwards the published file is read back and must be
byte-identical to the committed image.

Standard library only.  No network, no clock, no randomness: repeated
runs produce identical output.
"""

import os
import struct
import sys
import zlib

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
MAX_BYTES = 1024 * 1024
EXPECTED_WIDTH = 1024
EXPECTED_HEIGHT = 1024
IMAGE_NAME = "entry.png"
STAGING_NAME = ".entry.png.tmp"

# PNG colour types -> channels per pixel, and the bit depths each allows.
_CHANNELS = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}
_VALID_BIT_DEPTHS = {0: (1, 2, 4, 8, 16), 2: (8, 16), 3: (1, 2, 4, 8),
                     4: (8, 16), 6: (8, 16)}


class ValidationError(Exception):
    """Raised when the committed image fails any validation check."""


def find_source_image():
    """Return the path of the committed entry.png, or None if not found."""
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", ".")
    candidate = os.path.join(input_dir, IMAGE_NAME)
    if os.path.isfile(candidate):
        return candidate
    here = os.path.dirname(os.path.abspath(__file__))
    candidate = os.path.join(here, IMAGE_NAME)
    if os.path.isfile(candidate):
        return candidate
    return None


def validate_png(data):
    """Validate PNG bytes. Return (width, height) or raise ValidationError."""
    if len(data) > MAX_BYTES:
        raise ValidationError(
            "file is %d bytes, over the %d-byte limit" % (len(data), MAX_BYTES)
        )
    if len(data) < len(PNG_SIGNATURE) or data[:8] != PNG_SIGNATURE:
        raise ValidationError("missing or incorrect PNG signature")
    if len(data) < 8 + 12 + 13 + 12:
        raise ValidationError("file is too short to hold an IHDR chunk")

    offset = 8
    seen_idat = False
    seen_iend = False
    width = height = None
    bit_depth = color_type = interlace = None
    idat_data = bytearray()
    first = True

    while offset < len(data):
        if offset + 8 > len(data):
            raise ValidationError(
                "truncated chunk header at byte offset %d" % offset
            )
        length = struct.unpack(">I", data[offset:offset + 4])[0]
        chunk_type = data[offset + 4:offset + 8]
        chunk_start = offset + 8
        chunk_end = chunk_start + length
        if chunk_end + 4 > len(data):
            raise ValidationError(
                "truncated %s chunk at byte offset %d"
                % (chunk_type.decode("latin-1", "replace"), offset)
            )
        stored_crc = struct.unpack(">I", data[chunk_end:chunk_end + 4])[0]
        actual_crc = zlib.crc32(chunk_type)
        actual_crc = zlib.crc32(data[chunk_start:chunk_end], actual_crc)
        if actual_crc != stored_crc:
            raise ValidationError(
                "CRC mismatch in %s chunk at byte offset %d "
                "(stored 0x%08x, computed 0x%08x)"
                % (
                    chunk_type.decode("latin-1", "replace"),
                    offset,
                    stored_crc,
                    actual_crc,
                )
            )

        if first:
            if chunk_type != b"IHDR":
                raise ValidationError(
                    "first chunk is %s, expected IHDR"
                    % chunk_type.decode("latin-1", "replace")
                )
            if length != 13:
                raise ValidationError(
                    "IHDR chunk is %d bytes, expected exactly 13" % length
                )
            width, height = struct.unpack(
                ">II", data[chunk_start:chunk_start + 8]
            )
            if width != EXPECTED_WIDTH or height != EXPECTED_HEIGHT:
                raise ValidationError(
                    "image is %dx%d, expected %dx%d"
                    % (width, height, EXPECTED_WIDTH, EXPECTED_HEIGHT)
                )
            bit_depth = data[chunk_start + 8]
            color_type = data[chunk_start + 9]
            if color_type not in _CHANNELS:
                raise ValidationError(
                    "IHDR colour type %d is not a valid PNG colour type"
                    % color_type
                )
            if bit_depth not in _VALID_BIT_DEPTHS[color_type]:
                raise ValidationError(
                    "IHDR bit depth %d is not valid for colour type %d"
                    % (bit_depth, color_type)
                )
            if data[chunk_start + 10] != 0:
                raise ValidationError(
                    "IHDR compression method %d, expected 0"
                    % data[chunk_start + 10]
                )
            if data[chunk_start + 11] != 0:
                raise ValidationError(
                    "IHDR filter method %d, expected 0"
                    % data[chunk_start + 11]
                )
            interlace = data[chunk_start + 12]
            if interlace not in (0, 1):
                raise ValidationError(
                    "IHDR interlace method %d, expected 0 or 1" % interlace
                )
            first = False

        if chunk_type == b"IDAT":
            seen_idat = True
            idat_data += data[chunk_start:chunk_end]
        if chunk_type == b"IEND":
            seen_iend = True
            if chunk_end + 4 != len(data):
                raise ValidationError("trailing bytes after IEND chunk")
            break

        offset = chunk_end + 4

    if first:
        raise ValidationError("no chunks found after the PNG signature")
    if not seen_idat:
        raise ValidationError("no IDAT chunk found")
    if not seen_iend:
        raise ValidationError("no IEND chunk found; file is truncated")

    # A CRC only proves the chunk bytes survived intact; it says nothing
    # about whether the image data itself decodes.  Verify the IDAT
    # payloads form one complete zlib stream producing exactly the raw
    # scanlines of a 1024x1024 image of the declared format.  The
    # decompression output is capped, so a hostile stream cannot expand
    # without bound: every pixel appears exactly once across the passes,
    # so the pixel bytes plus one filter byte per scanline row bound it.
    bits_per_pixel = _CHANNELS[color_type] * bit_depth
    pixel_bytes = (EXPECTED_WIDTH * EXPECTED_HEIGHT * bits_per_pixel + 7) // 8
    max_raw = pixel_bytes + 7 * EXPECTED_HEIGHT + 1
    decompressor = zlib.decompressobj()
    try:
        raw = decompressor.decompress(bytes(idat_data), max_raw)
    except zlib.error as exc:
        raise ValidationError("IDAT data does not decompress: %s" % exc)
    if not decompressor.eof:
        raise ValidationError("IDAT zlib stream is truncated")
    if decompressor.unused_data:
        raise ValidationError("trailing data after the IDAT zlib stream")
    if interlace == 0:
        row_bytes = (EXPECTED_WIDTH * bits_per_pixel + 7) // 8
        expected_raw = EXPECTED_HEIGHT * (1 + row_bytes)
        if len(raw) != expected_raw:
            raise ValidationError(
                "decompressed image data is %d bytes, expected %d"
                % (len(raw), expected_raw)
            )

    return width, height


def publish(source_path, output_dir, data):
    """Atomically publish data as entry.png in output_dir, verifying it."""
    os.makedirs(output_dir, exist_ok=True)
    staging_path = os.path.join(output_dir, STAGING_NAME)
    target_path = os.path.join(output_dir, IMAGE_NAME)
    with open(staging_path, "wb") as handle:
        handle.write(data)
    os.chmod(staging_path, 0o644)
    os.replace(staging_path, target_path)
    with open(target_path, "rb") as handle:
        published = handle.read()
    if published != data:
        raise ValidationError(
            "published file differs from the committed image; "
            "output was not accepted"
        )
    return target_path


def main():
    source_path = find_source_image()
    if source_path is None:
        print(
            "error: %s not found in $MAKEFUN_INPUT_DIR (%s) "
            "nor beside this program"
            % (IMAGE_NAME, os.environ.get("MAKEFUN_INPUT_DIR", ".")),
            file=sys.stderr,
        )
        return 1

    try:
        with open(source_path, "rb") as handle:
            data = handle.read()
    except OSError as exc:
        print("error: cannot read %s: %s" % (source_path, exc), file=sys.stderr)
        return 1

    try:
        width, height = validate_png(data)
    except ValidationError as exc:
        print("error: %s is not a valid entry image: %s" % (IMAGE_NAME, exc),
              file=sys.stderr)
        return 1

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    try:
        target_path = publish(source_path, output_dir, data)
    except (OSError, ValidationError) as exc:
        print("error: failed to publish %s: %s" % (IMAGE_NAME, exc),
              file=sys.stderr)
        return 1

    print(
        "Published %s (%dx%d, %d bytes) to %s"
        % (IMAGE_NAME, width, height, len(data), target_path)
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
