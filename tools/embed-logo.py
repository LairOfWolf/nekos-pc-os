#!/usr/bin/env python3
"""Put the fox logo into the icons and the fox wallpaper.

The logo is one picture, shared/artwork/nekos-logo.png (square, transparent
background, 256 pixels or larger). The system uses it as scalable icons
(nekos-fox for programs and the account picture, nekos-start for the menu
button) and inside the fox wallpaper. Those are SVG files, so the picture is
embedded in them. Run this after replacing nekos-logo.png:

    python tools/embed-logo.py

Needs only Python 3. Then commit the changed files; shared/install.sh makes
everything else (account picture, installer logo, wallpapers) from them.
"""
import base64
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOGO = os.path.join(ROOT, "shared", "artwork", "nekos-logo.png")
ICONS = os.path.join(ROOT, "shared", "rootfs", "usr", "share", "icons", "hicolor", "scalable", "apps")
WALLPAPER = os.path.join(ROOT, "shared", "artwork", "nekos-wallpaper.svg")

ICON = """<?xml version="1.0" encoding="UTF-8"?>
<!-- %s Made from shared/artwork/nekos-logo.png by tools/embed-logo.py. -->
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="128" height="128" viewBox="0 0 128 128">
  <image x="0" y="0" width="128" height="128" xlink:href="%s"/>
</svg>
"""


def write(path, text):
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)


def main():
    with open(LOGO, "rb") as fh:
        data = fh.read()
    if data[:8] != b"\x89PNG\r\n\x1a\n":
        sys.exit("%s is not a PNG file." % LOGO)
    href = "data:image/png;base64," + base64.b64encode(data).decode("ascii")

    write(os.path.join(ICONS, "nekos-fox.svg"), ICON % ("Nekos OS fox logo.", href))
    write(os.path.join(ICONS, "nekos-start.svg"), ICON % ("Nekos OS menu button: the fox logo.", href))

    with open(WALLPAPER, encoding="utf-8") as fh:
        svg = fh.read()
    svg, count = re.subn(r'(<image id="nekos-logo"[^>]*xlink:href=")[^"]*(")',
                         lambda m: m.group(1) + href + m.group(2), svg)
    if count != 1:
        sys.exit('%s has no <image id="nekos-logo"> to update.' % WALLPAPER)
    write(WALLPAPER, svg)
    print("Logo embedded in nekos-fox.svg, nekos-start.svg and nekos-wallpaper.svg.")


if __name__ == "__main__":
    main()
