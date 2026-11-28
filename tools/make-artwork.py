#!/usr/bin/env python3
"""Make the rubbish bin icons and the mouse pointer from their pictures.

Sources (square PNGs with a transparent background, 256 pixels or larger):

    shared/artwork/nekos-bin.png      the rubbish bin on the desktop
    shared/artwork/nekos-cursor.png   the mouse pointer (a paw)

Run this after replacing either picture, then commit the changed files:

    python tools/make-artwork.py

Needs Python 3 with Pillow (pip install pillow).

What it writes, under shared/rootfs/usr/share/icons/Nekos/ (the "Nekos" icon
and pointer theme, which sits on top of the stock icon theme):

    <size>x<size>/places/user-trash.png and user-trash-full.png
    cursors/default, left_ptr, arrow, top_left_arrow   (the normal pointer)

Every other pointer shape (text, resize, hand, busy) comes from the stock
theme. The click point of the paw is its centre: whatever is under the
middle of the paw is what gets clicked.
"""
import os
import struct
import sys

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ART = os.path.join(ROOT, "shared", "artwork")
THEME = os.path.join(ROOT, "shared", "rootfs", "usr", "share", "icons", "Nekos")

ICON_SIZES = (16, 24, 32, 48, 64, 96, 128, 256)
# Pointer pictures by nominal size. The desktop picks the one matching its
# pointer size setting (24 unless changed in Mouse and Touchpad settings).
CURSOR_SIZES = (24, 32, 48, 64, 96)
POINTER_NAMES = ("default", "left_ptr", "arrow", "top_left_arrow")
XCURSOR_IMAGE = 0xFFFD0002


def load_square(name):
    """The picture trimmed to what is drawn, centred on a square canvas."""
    path = os.path.join(ART, name)
    im = Image.open(path).convert("RGBA")
    box = im.getchannel("A").getbbox()
    if box is None:
        sys.exit("%s is completely transparent." % path)
    im = im.crop(box)
    side = max(im.size)
    square = Image.new("RGBA", (side, side), (0, 0, 0, 0))
    square.paste(im, ((side - im.width) // 2, (side - im.height) // 2))
    return square


def write_icons(source):
    for size in ICON_SIZES:
        folder = os.path.join(THEME, "%dx%d" % (size, size), "places")
        os.makedirs(folder, exist_ok=True)
        icon = source.resize((size, size), Image.LANCZOS)
        for name in ("user-trash", "user-trash-full"):
            icon.save(os.path.join(folder, name + ".png"), optimize=True)


def xcursor(images):
    """An Xcursor file holding one picture per size: [(size, xhot, yhot, RGBA image)]."""
    header = struct.pack("<4sIII", b"Xcur", 16, 0x10000, len(images))
    toc, chunks = b"", b""
    offset = 16 + 12 * len(images)
    for size, xhot, yhot, im in images:
        raw = im.tobytes()          # red, green, blue, alpha for each pixel
        pixels = bytearray()
        for i in range(0, len(raw), 4):
            r, g, b, a = raw[i:i + 4]
            # Xcursor wants premultiplied colour, stored blue-green-red-alpha.
            pixels += bytes((b * a // 255, g * a // 255, r * a // 255, a))
        chunk = struct.pack("<9I", 36, XCURSOR_IMAGE, size, 1, im.width, im.height, xhot, yhot, 0) + bytes(pixels)
        toc += struct.pack("<3I", XCURSOR_IMAGE, size, offset)
        offset += len(chunk)
        chunks += chunk
    return header + toc + chunks


def write_cursors(source):
    images = []
    for size in CURSOR_SIZES:
        im = source.resize((size, size), Image.LANCZOS)
        images.append((size, size // 2, size // 2, im))
    data = xcursor(images)
    folder = os.path.join(THEME, "cursors")
    os.makedirs(folder, exist_ok=True)
    # Plain copies under each name programs ask for (no symbolic links:
    # shared/install.sh does not copy those).
    for name in POINTER_NAMES:
        with open(os.path.join(folder, name), "wb") as fh:
            fh.write(data)


def main():
    write_icons(load_square("nekos-bin.png"))
    write_cursors(load_square("nekos-cursor.png"))
    print("Rubbish bin icons (%d sizes) and the pointer (%d sizes) written to %s"
          % (len(ICON_SIZES), len(CURSOR_SIZES), os.path.relpath(THEME, ROOT)))


if __name__ == "__main__":
    main()
