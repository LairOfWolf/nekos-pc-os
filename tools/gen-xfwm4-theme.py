#!/usr/bin/env python3
"""Generate the Nekos xfwm4 window-frame theme (title bar, borders, buttons).

The frame art is original and fully described by this script: glossy slate-blue
title bars, amber hover highlights and a warm red close button. Run it after
changing any colour or size here; it rewrites
shared/rootfs/usr/share/themes/Nekos/xfwm4/ and the result is committed.

    python tools/gen-xfwm4-theme.py
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "shared/rootfs/usr/share/themes/Nekos/xfwm4"

TITLE_H = 28      # title bar height
BORDER = 4        # left / right / bottom border thickness
RADIUS = 5        # top corner radius
CORNER_W = 6      # width of the top corner pieces

PALETTE = {
    "active": {
        "outline": "#1c2e45",
        "hi": "#b9d0ea",          # 1px highlight under the top outline
        "g0": "#86a8d2", "g1": "#5a7fac", "g2": "#486c98", "g3": "#3d5f89",
        "edge_hi": "#6d90bb",     # inner lighter line of the side borders
        "body": "#3d5f89",
    },
    "inactive": {
        "outline": "#5c6b7c",
        "hi": "#d5dde6",
        "g0": "#b6c2d0", "g1": "#9dacbd", "g2": "#8e9eb1", "g3": "#8394a8",
        "edge_hi": "#a3b1c1",
        "body": "#8394a8",
    },
}

# Button face gradients: (top, upper-mid, lower-mid, bottom, border)
FACES = {
    "normal":        ("#ffffff38", "#ffffff1c", "#ffffff0a", "#ffffff14", "#14233799"),
    "inactive":      ("#ffffff30", "#ffffff18", "#ffffff08", "#ffffff10", "#3c4a5a80"),
    "prelight":      ("#ffe09a", "#fbbf55", "#f3a233", "#f6b042", "#8a4f10"),
    "pressed":       ("#e59a34", "#d9861f", "#c97514", "#d98a26", "#6e3d0a"),
    "close":         ("#f0a092", "#dd6b5a", "#c9463a", "#d45a4c", "#6e1c14"),
    "close-inactive": ("#ffffff30", "#ffffff18", "#ffffff08", "#ffffff10", "#3c4a5a80"),
    "close-prelight": ("#ffb9a8", "#f47a66", "#e2503f", "#ee6b58", "#7a1f15"),
    "close-pressed":  ("#c95a4b", "#b23c2f", "#9c2a1f", "#ad382b", "#551109"),
}


def svg(w, h, body, defs=""):
    return (
        f'<?xml version="1.0" encoding="UTF-8"?>\n'
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n'
        f"<defs>{defs}</defs>\n{body}\n</svg>\n"
    )


def title_gradient(p, gid="t"):
    return (
        f'<linearGradient id="{gid}" x1="0" y1="0" x2="0" y2="{TITLE_H}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{p["g0"]}"/>'
        f'<stop offset="0.46" stop-color="{p["g1"]}"/>'
        f'<stop offset="0.5" stop-color="{p["g2"]}"/>'
        f'<stop offset="1" stop-color="{p["g3"]}"/>'
        f"</linearGradient>"
    )


def title_strip(p, w):
    """Opaque title-bar background of width w: outline, highlight, gloss gradient."""
    return (
        f'<rect width="{w}" height="{TITLE_H}" fill="url(#t)" shape-rendering="crispEdges"/>'
        f'<rect width="{w}" height="1" fill="{p["outline"]}" shape-rendering="crispEdges"/>'
        f'<rect y="1" width="{w}" height="1" fill="{p["hi"]}" shape-rendering="crispEdges"/>'
    )


def title_piece(state):
    p = PALETTE[state]
    return svg(8, TITLE_H, title_strip(p, 8), title_gradient(p))


def top_corner(state, right=False):
    p = PALETTE[state]
    w, r = CORNER_W, RADIUS
    # Rounded outer shape, then outline and highlight strokes following the curve.
    shape = f"M0 {TITLE_H} V{r} A{r} {r} 0 0 1 {r} 0 H{w} V{TITLE_H} Z"
    outline = f"M0.5 {TITLE_H} V{r} A{r - 0.5} {r - 0.5} 0 0 1 {r} 0.5 H{w}"
    hi = f"M1.5 {TITLE_H} V{r + 0.5} A{r - 1.5} {r - 1.5} 0 0 1 {r + 0.5} 1.5 H{w}"
    body = (
        f'<path d="{shape}" fill="url(#t)"/>'
        f'<path d="{hi}" fill="none" stroke="{p["edge_hi"]}" stroke-width="1"/>'
        f'<path d="{outline}" fill="none" stroke="{p["outline"]}" stroke-width="1"/>'
    )
    if right:
        body = f'<g transform="translate({w} 0) scale(-1 1)">{body}</g>'
    return svg(w, TITLE_H, body, title_gradient(p))


def side(state, right=False):
    p = PALETTE[state]
    body = (
        f'<rect width="{BORDER}" height="8" fill="{p["body"]}" shape-rendering="crispEdges"/>'
        f'<rect x="1" width="1" height="8" fill="{p["edge_hi"]}" shape-rendering="crispEdges"/>'
        f'<rect width="1" height="8" fill="{p["outline"]}" shape-rendering="crispEdges"/>'
    )
    if right:
        body = f'<g transform="translate({BORDER} 0) scale(-1 1)">{body}</g>'
    return svg(BORDER, 8, body)


def bottom(state):
    p = PALETTE[state]
    body = (
        f'<rect width="8" height="{BORDER}" fill="{p["body"]}" shape-rendering="crispEdges"/>'
        f'<rect y="{BORDER - 1}" width="8" height="1" fill="{p["outline"]}" shape-rendering="crispEdges"/>'
    )
    return svg(8, BORDER, body)


def bottom_corner(state, right=False):
    p = PALETTE[state]
    b = BORDER
    body = (
        f'<rect width="{b}" height="{b}" fill="{p["body"]}" shape-rendering="crispEdges"/>'
        f'<rect x="1" width="1" height="{b - 1}" fill="{p["edge_hi"]}" shape-rendering="crispEdges"/>'
        f'<rect width="1" height="{b}" fill="{p["outline"]}" shape-rendering="crispEdges"/>'
        f'<rect y="{b - 1}" width="{b}" height="1" fill="{p["outline"]}" shape-rendering="crispEdges"/>'
    )
    if right:
        body = f'<g transform="translate({b} 0) scale(-1 1)">{body}</g>'
    return svg(b, b, body)


GLYPHS = {
    # Drawn on a button of width w; cx is the horizontal centre, glyph sits around y=10.
    "hide": lambda cx: f'<rect x="{cx - 5}" y="12" width="10" height="3" rx="1"/>',
    "maximize": lambda cx: (
        f'<path d="M{cx - 5} 5 h10 v10 h-10 Z M{cx - 3} 8 v5 h6 v-5 Z" fill-rule="evenodd"/>'
    ),
    "maximize-toggled": lambda cx: (
        f'<path d="M{cx - 2} 4 h8 v8 h-2 v-5 h-6 Z"/>'
        f'<path d="M{cx - 6} 8 h8 v8 h-8 Z M{cx - 4} 11 v3 h4 v-3 Z" fill-rule="evenodd"/>'
    ),
    "close": lambda cx: (
        f'<path d="M{cx - 5} 6 l2 -2 l3 3 l3 -3 l2 2 l-3 3 l3 3 l-2 2 l-3 -3 l-3 3 l-2 -2 l3 -3 Z"/>'
    ),
}
BUTTON_W = {"hide": 28, "maximize": 28, "maximize-toggled": 28, "close": 46}
FACE_H = 19  # the button face hangs from the top edge of the title bar


def button(kind, state):
    """state: active | inactive | prelight | pressed"""
    frame = "inactive" if state == "inactive" else "active"
    p = PALETTE[frame]
    w = BUTTON_W[kind]
    if kind == "close":
        face = {"active": "close", "inactive": "close-inactive",
                "prelight": "close-prelight", "pressed": "close-pressed"}[state]
    else:
        face = {"active": "normal", "inactive": "inactive",
                "prelight": "prelight", "pressed": "pressed"}[state]
    f0, f1, f2, f3, fb = FACES[face]
    defs = title_gradient(p) + (
        f'<linearGradient id="f" x1="0" y1="1" x2="0" y2="{FACE_H}" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{f0}"/><stop offset="0.48" stop-color="{f1}"/>'
        f'<stop offset="0.52" stop-color="{f2}"/><stop offset="1" stop-color="{f3}"/>'
        f"</linearGradient>"
    )
    r = 4
    face_path = f"M0.5 1 V{FACE_H - r} A{r} {r} 0 0 0 {r + 0.5} {FACE_H} H{w - r - 0.5} A{r} {r} 0 0 0 {w - 0.5} {FACE_H - r} V1 Z"
    glyph_fill = "#ffffff" if state != "inactive" else "#eef2f6"
    shadow = "#14233780" if state != "inactive" else "#3c4a5a60"
    glyph = GLYPHS[kind](w // 2)
    body = (
        title_strip(p, w)
        + f'<path d="{face_path}" fill="url(#f)" stroke="{fb}" stroke-width="1"/>'
        + f'<rect x="1" y="1" width="{w - 2}" height="1" fill="#ffffff" opacity="0.45" shape-rendering="crispEdges"/>'
        + f'<g fill="{shadow}" transform="translate(0 1)">{glyph}</g>'
        + f'<g fill="{glyph_fill}">{glyph}</g>'
    )
    return svg(w, TITLE_H, body, defs)


def menu_button(state):
    frame = "inactive" if state == "inactive" else "active"
    p = PALETTE[frame]
    return svg(24, TITLE_H, title_strip(p, 24), title_gradient(p))


THEMERC = """\
# Nekos xfwm4 theme. Generated by tools/gen-xfwm4-theme.py; edit the generator.
active_text_color=#ffffff
active_text_shadow_color=#1c2e45
inactive_text_color=#f4f6f9
inactive_text_shadow_color=#5c6b7c
title_shadow_active=true
title_shadow_inactive=true
full_width_title=true
title_alignment=left
title_vertical_offset_active=1
title_vertical_offset_inactive=1
title_horizontal_offset=4
button_layout=O|HMC
button_offset=5
button_spacing=0
maximized_offset=0
show_app_icon=true
shadow_delta_height=2
shadow_delta_width=0
shadow_delta_x=0
shadow_delta_y=-4
shadow_opacity=45
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for old in OUT.glob("*.svg"):
        old.unlink()
    files = {}
    for st in ("active", "inactive"):
        files[f"top-left-{st}"] = top_corner(st)
        files[f"top-right-{st}"] = top_corner(st, right=True)
        for n in range(1, 6):
            files[f"title-{n}-{st}"] = title_piece(st)
        files[f"left-{st}"] = side(st)
        files[f"right-{st}"] = side(st, right=True)
        files[f"bottom-{st}"] = bottom(st)
        files[f"bottom-left-{st}"] = bottom_corner(st)
        files[f"bottom-right-{st}"] = bottom_corner(st, right=True)
    for kind in BUTTON_W:
        for st in ("active", "inactive", "prelight", "pressed"):
            files[f"{kind}-{st}"] = button(kind, st)
    for st in ("active", "inactive", "prelight", "pressed"):
        files[f"menu-{st}"] = menu_button(st)
    for name, data in files.items():
        (OUT / f"{name}.svg").write_text(data, encoding="utf-8", newline="\n")
    (OUT / "themerc").write_text(THEMERC, encoding="utf-8", newline="\n")
    print(f"wrote {len(files)} images + themerc to {OUT}")


if __name__ == "__main__":
    main()
