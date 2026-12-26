#!/usr/bin/env python3
"""Eight Arms, One Ramen Pot.

Writes the bundled square illustration of the octopus ramen chef to
/output/entry.png. The picture is a JPEG (the gate accepts a whole
PNG or JPEG); it is copied byte for byte so every run is identical.
"""

import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SOURCE = os.path.join(HERE, "ramen.jpg")
TARGET = "/output/entry.png"
MAX_BYTES = 1024 * 1024  # the gate's 1 MiB cap


def jpeg_size(data):
    """Return (width, height) from the JPEG start-of-frame segment."""
    i = 2
    while i + 9 < len(data):
        if data[i] != 0xFF:
            break
        marker = data[i + 1]
        if marker in (0xC0, 0xC1, 0xC2):  # SOF0/1/2 carry the dimensions
            height = (data[i + 5] << 8) | data[i + 6]
            width = (data[i + 7] << 8) | data[i + 8]
            return width, height
        length = (data[i + 2] << 8) | data[i + 3]
        i += 2 + length
    return None


def main():
    with open(SOURCE, "rb") as fh:
        picture = fh.read()
    if not picture or len(picture) > MAX_BYTES:
        sys.exit("bundled picture missing or over the 1 MiB gate")
    if picture[:2] != b"\xff\xd8":  # JPEG start-of-image marker
        sys.exit("bundled picture is not a whole JPEG")
    if picture[-2:] != b"\xff\xd9":  # JPEG end-of-image marker: whole file
        sys.exit("bundled picture is truncated")
    if jpeg_size(picture) != (1024, 1024):  # the gate's exact square
        sys.exit("bundled picture is not 1024x1024")
    os.makedirs(os.path.dirname(TARGET), exist_ok=True)
    with open(TARGET, "wb") as fh:
        fh.write(picture)


if __name__ == "__main__":
    main()
