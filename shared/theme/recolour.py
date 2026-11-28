#!/usr/bin/env python3
"""Shift a GTK theme's blue accent colours to Nekos amber.

Usage: recolour.py FILE...

Every colour in the given CSS / gtkrc / SVG / PNG files whose hue lies in the base
theme's accent-blue range is rotated to amber, keeping its relative lightness
and saturation, so hover, pressed and focus shades stay consistent with each
other. Greys and all other hues are left untouched.

Change TARGET_HUE (degrees) to retint the whole desktop accent.
"""
import colorsys
import re
import sys

SOURCE_HUE = (195.0, 240.0)   # the base theme's accent blues
MIN_SATURATION = 0.30         # leaves blue-ish greys alone
TARGET_HUE = 37.0             # Nekos amber
LIGHTEN = 0.03                # amber reads darker than blue at equal lightness
SATURATE = 0.08


def shift(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    if not (SOURCE_HUE[0] <= h * 360.0 <= SOURCE_HUE[1]):
        return None
    if s < MIN_SATURATION or l < 0.06 or l > 0.97:
        return None
    l2 = min(0.97, l + LIGHTEN)
    s2 = min(1.0, s + SATURATE)
    r2, g2, b2 = colorsys.hls_to_rgb(TARGET_HUE / 360.0, l2, s2)
    return round(r2 * 255), round(g2 * 255), round(b2 * 255)


def hex6(match):
    value = match.group(1)
    new = shift(int(value[0:2], 16), int(value[2:4], 16), int(value[4:6], 16))
    if new is None:
        return match.group(0)
    return "#%02x%02x%02x" % new + (match.group(2) or "")


def rgb(match):
    new = shift(int(match.group(2)), int(match.group(3)), int(match.group(4)))
    if new is None:
        return match.group(0)
    return "%s(%d, %d, %d" % (match.group(1), *new)


HEX_RE = re.compile(r"#([0-9a-fA-F]{6})([0-9a-fA-F]{2})?\b")
RGB_RE = re.compile(r"\b(rgba?)\(\s*(\d{1,3})\s*,\s*(\d{1,3})\s*,\s*(\d{1,3})")


def recolour_png(path):
    """Shift accent-coloured pixels in a small PNG asset (check boxes, sliders...)."""
    import gi
    gi.require_version("GdkPixbuf", "2.0")
    from gi.repository import GdkPixbuf, GLib

    pixbuf = GdkPixbuf.Pixbuf.new_from_file(path)
    if pixbuf.get_bits_per_sample() != 8 or pixbuf.get_width() * pixbuf.get_height() > 400 * 400:
        return False
    channels = pixbuf.get_n_channels()
    stride = pixbuf.get_rowstride()
    width, height = pixbuf.get_width(), pixbuf.get_height()
    data = bytearray(pixbuf.get_pixels())
    cache = {}
    dirty = False
    for y in range(height):
        row = y * stride
        for x in range(width):
            i = row + x * channels
            if channels == 4 and data[i + 3] == 0:
                continue
            key = (data[i], data[i + 1], data[i + 2])
            if key not in cache:
                cache[key] = shift(*key)
            new = cache[key]
            if new is not None:
                data[i], data[i + 1], data[i + 2] = new
                dirty = True
    if not dirty:
        return False
    out = GdkPixbuf.Pixbuf.new_from_bytes(
        GLib.Bytes.new(bytes(data)), pixbuf.get_colorspace(), pixbuf.get_has_alpha(),
        8, width, height, stride)
    out.savev(path, "png", [], [])
    return True


def main():
    changed = 0
    for path in sys.argv[1:]:
        if path.lower().endswith(".png"):
            try:
                changed += recolour_png(path)
            except Exception as exc:  # a broken asset must not stop the build
                print(f"skipped {path}: {exc}", file=sys.stderr)
            continue
        try:
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        except (OSError, UnicodeDecodeError):
            continue
        new = RGB_RE.sub(rgb, HEX_RE.sub(hex6, text))
        if new != text:
            with open(path, "w", encoding="utf-8") as fh:
                fh.write(new)
            changed += 1
    print(f"recoloured {changed} of {len(sys.argv) - 1} files")


if __name__ == "__main__":
    main()
