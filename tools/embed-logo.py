#!/usr/bin/env python3
"""Put the fox logo into the icons and the fox wallpaper.

The logo is one picture, shared/artwork/nekos-logo.png (square, transparent
background, 256 pixels or larger). The system uses it as scalable icons
(nekos-fox for programs and the account picture, nekos-start for the menu
button, nekos-pc for Neko PC) and inside the fox wallpaper. Those are SVG files, so the picture is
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


# Neko PC: a monitor with the fox on its screen.
PC_ICON = """<?xml version="1.0" encoding="UTF-8"?>
<!-- Neko PC icon: a monitor showing the fox logo. Made from
     shared/artwork/nekos-logo.png by tools/embed-logo.py. -->
<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="128" height="128" viewBox="0 0 128 128">
  <defs>
    <linearGradient id="frame" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#9fb6d6"/>
      <stop offset="1" stop-color="#4f6a8f"/>
    </linearGradient>
    <linearGradient id="screen" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0" stop-color="#1d3a63"/>
      <stop offset="0.55" stop-color="#0f2140"/>
      <stop offset="1" stop-color="#0a1428"/>
    </linearGradient>
    <linearGradient id="stand" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#6d85a8"/>
      <stop offset="1" stop-color="#3d5475"/>
    </linearGradient>
    <linearGradient id="shine" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#ffffff" stop-opacity="0.30"/>
      <stop offset="1" stop-color="#ffffff" stop-opacity="0"/>
    </linearGradient>
  </defs>
  <path d="M50 90 H78 L83 108 H45 Z" fill="url(#stand)" stroke="#16263a" stroke-width="2.5" stroke-linejoin="round"/>
  <rect x="30" y="106" width="68" height="11" rx="5" fill="url(#frame)" stroke="#16263a" stroke-width="2.5"/>
  <rect x="6" y="10" width="116" height="82" rx="9" fill="url(#frame)" stroke="#16263a" stroke-width="3"/>
  <rect x="14" y="18" width="100" height="66" rx="3" fill="url(#screen)" stroke="#16263a" stroke-width="1.5"/>
  <image x="35" y="22" width="58" height="58" xlink:href="%s"/>
  <path d="M15 19 H113 V40 Q64 28 15 46 Z" fill="url(#shine)"/>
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
    write(os.path.join(ICONS, "nekos-pc.svg"), PC_ICON % href)

    with open(WALLPAPER, encoding="utf-8") as fh:
        svg = fh.read()
    svg, count = re.subn(r'(<image id="nekos-logo"[^>]*xlink:href=")[^"]*(")',
                         lambda m: m.group(1) + href + m.group(2), svg)
    if count != 1:
        sys.exit('%s has no <image id="nekos-logo"> to update.' % WALLPAPER)
    write(WALLPAPER, svg)
    print("Logo embedded in nekos-fox.svg, nekos-start.svg, nekos-pc.svg and nekos-wallpaper.svg.")


if __name__ == "__main__":
    main()
