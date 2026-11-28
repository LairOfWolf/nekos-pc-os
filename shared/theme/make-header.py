#!/usr/bin/env python3
"""Draw the terminal welcome banner once, at install time.

Writes /etc/nekos/header.ansi: a small fox and "NEKOS PI OS" in block letters
with a crimson > violet > blue > cyan gradient (24-bit colour). The shell only
prints this file and adds one status line, so opening a terminal stays fast.

    make-header.py [output-file]
"""
import sys

FOX = [
    r" /\___/\ ",
    r" \ o o / ",
    r"  \_v_/  ",
]

# Two-row block letters.
GLYPHS = {
    "N": ("█▄ █", "█ ▀█"),
    "E": ("█▀▀", "██▄"),
    "K": ("█▄▀", "█ █"),
    "O": ("█▀█", "█▄█"),
    "S": ("█▀", "▄█"),
    "P": ("█▀█", "█▀▀"),
    "I": ("█", "█"),
    " ": ("  ", "  "),
}
TEXT = "NEKOS PI OS"

# Gradient stops across the lettering, left to right.
STOPS = [(255, 79, 109), (197, 99, 255), (88, 166, 255), (47, 217, 230)]
FOX_RGB = (255, 193, 69)
EYE_RGB = (47, 217, 230)


def gradient(t):
    span = t * (len(STOPS) - 1)
    i = min(int(span), len(STOPS) - 2)
    f = span - i
    a, b = STOPS[i], STOPS[i + 1]
    return tuple(round(a[k] + (b[k] - a[k]) * f) for k in range(3))


def paint(text, rgb):
    return "\x1b[38;2;%d;%d;%dm%s" % (*rgb, text)


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "/etc/nekos/header.ansi"
    rows = ["", ""]
    for ch in TEXT:
        top, bottom = GLYPHS[ch]
        rows[0] += top + " "
        rows[1] += bottom + " "
    width = max(len(r) for r in rows)

    lines = []
    for n in range(3):
        fox = ""
        for ch in FOX[n]:
            fox += paint(ch, EYE_RGB if ch == "o" else FOX_RGB)
        line = "\x1b[1m" + fox + "   "
        if n < 2:
            for col, ch in enumerate(rows[n]):
                line += paint(ch, gradient(col / max(1, width - 1))) if ch != " " else " "
        lines.append(line + "\x1b[0m")
    # Three rows, no trailing newline: the shell adds the status lines below.
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("\n".join(lines[:2]) + "\n" + lines[2])


if __name__ == "__main__":
    main()
