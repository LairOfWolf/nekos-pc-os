"""The Nekos look for Nekos's own programs (Nekos Settings, the app menu).

One dark "night sky" style, the same family as the Task Manager: deep navy
surfaces, white text, a cyan accent. Programs add the class "nk" to their
window and call apply_css() once.
"""
import math

import cairo
import math

import cairo
import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GdkPixbuf, GLib, Gtk, Pango  # noqa: E402

ACCENT = "#2fd9e6"

CSS = b"""
window.nk { background-color: #0b1220; color: #d7e3f7; }
.nk label { color: #d7e3f7; }
.nk .nk-side { background-color: #0e1629; border-right: 1px solid rgba(255,255,255,0.07); }
.nk .nk-brand { color: #ffffff; font-weight: 700; letter-spacing: 1px; }
.nk .nk-dim, .nk label.nk-dim { color: #8a9bb8; }
.nk .nk-small { font-size: 9pt; }
.nk .nk-title { font-size: 17pt; font-weight: 600; color: #ffffff; }
.nk .nk-big { font-size: 20pt; font-weight: 700; color: #ffffff; }
.nk .nk-head { font-size: 11pt; font-weight: 600; color: #ffffff; }
.nk .nk-section { font-size: 8pt; font-weight: 700; letter-spacing: 1px; color: #6f83a6; }
.nk .nk-value { font-size: 12pt; font-weight: 600; color: #ffffff; }
.nk .nk-good { color: #4be3a4; }
.nk .nk-warn { color: #ffc145; }
.nk .nk-bad { color: #ff4f6d; }

.nk button { background-image: none; box-shadow: none; text-shadow: none; -gtk-icon-shadow: none;
    outline-color: rgba(47,217,230,0.5); }
.nk button.nk-nav { padding: 9px 12px; border-radius: 8px; border: 1px solid transparent;
    background-color: transparent; color: #c5d1e6; }
.nk button.nk-nav label { color: #c5d1e6; }
.nk button.nk-nav:hover { background-color: rgba(255,255,255,0.06); }
.nk button.nk-nav:checked { background-color: rgba(47,217,230,0.13); box-shadow: inset 3px 0 0 #2fd9e6; }
.nk button.nk-nav:checked label { color: #ffffff; }
.nk button.nk-btn { background-color: #17223b; color: #e8f0ff; border: 1px solid rgba(255,255,255,0.14);
    border-radius: 8px; padding: 7px 16px; }
.nk button.nk-btn label { color: #e8f0ff; }
.nk button.nk-btn:hover { background-color: #21304f; }
.nk button.nk-btn:disabled { background-color: #121a2c; border-color: rgba(255,255,255,0.06); }
.nk button.nk-btn:disabled label { color: #55647f; }
.nk button.nk-primary { background-color: #17a9b6; border-color: #2fd9e6; }
.nk button.nk-primary label { color: #ffffff; font-weight: 600; }
.nk button.nk-primary:hover { background-color: #1fc0cd; }
.nk button.nk-tile { background-color: #0e1629; border: 1px solid rgba(255,255,255,0.08);
    border-radius: 10px; padding: 12px 14px; }
.nk button.nk-tile:hover { background-color: #15203a; border-color: rgba(47,217,230,0.45); }
.nk button.nk-flat { background-color: transparent; border: 1px solid transparent; border-radius: 8px;
    padding: 6px 8px; }
.nk button.nk-flat:hover { background-color: rgba(255,255,255,0.08); }
.nk button.nk-danger:hover { background-color: rgba(255,79,109,0.22); }
/* Outline (symbolic) icons take the text colour, so they show on the dark surface. */
.nk button image, .nk list row image { color: #c5d1e6; }
.nk button.nk-flat:hover image, .nk button.nk-nav:checked image { color: #ffffff; }

.nk .nk-card { background-color: #0e1629; border: 1px solid rgba(255,255,255,0.08);
    border-radius: 12px; padding: 14px 16px; }
.nk .nk-row { padding: 10px 2px; }
.nk separator { background-color: rgba(255,255,255,0.08); min-height: 1px; min-width: 1px; }

.nk switch { background-image: none; background-color: #1b2742; border: 1px solid rgba(255,255,255,0.16);
    border-radius: 14px; min-width: 44px; min-height: 22px; box-shadow: none; color: transparent;
    font-size: 1px; }
.nk switch:checked { background-color: #17a9b6; border-color: #2fd9e6; }
.nk switch slider { background-image: none; background-color: #e8f0ff; border: none; border-radius: 11px;
    min-width: 20px; min-height: 20px; margin: 1px; box-shadow: none; }
.nk switch image { color: transparent; }

.nk entry { background-image: none; background-color: #121c33; color: #e8f0ff; caret-color: #2fd9e6;
    border: 1px solid rgba(255,255,255,0.14); border-radius: 8px; box-shadow: none; padding: 7px 10px; }
.nk entry:focus { border-color: #2fd9e6; }
.nk entry image { color: #8a9bb8; }
.nk scrolledwindow, .nk viewport, .nk list { background-color: transparent; border: none; }
.nk list row { background-color: transparent; border-radius: 8px; padding: 5px 8px; margin: 1px 4px;
    border: 1px solid transparent; }
.nk list row:hover { background-color: rgba(255,255,255,0.06); }
.nk list row:selected { background-color: rgba(47,217,230,0.16); border-color: rgba(47,217,230,0.40); }
.nk list row:selected label { color: #ffffff; }
.nk scrollbar { background-color: transparent; border: none; }
.nk scrollbar slider { background-color: rgba(255,255,255,0.20); border-radius: 6px;
    min-width: 6px; min-height: 6px; border: 2px solid transparent; }
.nk scrollbar slider:hover { background-color: rgba(255,255,255,0.34); }
.nk spinner { color: #2fd9e6; }
window.nk-menu { border: 1px solid rgba(255,255,255,0.14); }
"""

_applied = False


def apply_css():
    """Load the Nekos style for this program (once)."""
    global _applied
    if _applied:
        return
    provider = Gtk.CssProvider()
    provider.load_from_data(CSS)
    Gtk.StyleContext.add_provider_for_screen(
        Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 1)
    _applied = True


def label(text="", *classes, xalign=0.0, wrap=False, selectable=False, ellipsize=False):
    widget = Gtk.Label(label=text, xalign=xalign)
    widget.set_selectable(selectable)
    if wrap:
        widget.set_line_wrap(True)
        widget.set_xalign(xalign)
    if ellipsize:
        widget.set_ellipsize(Pango.EllipsizeMode.END)
    ctx = widget.get_style_context()
    for name in classes:
        ctx.add_class(name)
    return widget


def icon(name, size, fallback="application-x-executable"):
    """A themed icon as a picture of exactly `size` pixels."""
    theme = Gtk.IconTheme.get_default()
    for candidate in (name, fallback):
        if not candidate:
            continue
        try:
            if candidate.startswith("/"):
                pix = GdkPixbuf.Pixbuf.new_from_file_at_size(candidate, size, size)
            else:
                pix = theme.load_icon(candidate, size, Gtk.IconLookupFlags.FORCE_SIZE)
            return Gtk.Image.new_from_pixbuf(pix)
        except GLib.Error:
            continue
    return Gtk.Image()


def square_pixbuf(path, size):
    """The middle of a picture as a square of `size` pixels (the way a profile
    picture is cut). Raises GLib.Error if the file is not a picture."""
    _kind, width, height = GdkPixbuf.Pixbuf.get_file_info(path)
    if not width or not height:
        raise GLib.Error("not a picture")
    # Read it small: the shorter side becomes `size`.
    if width >= height:
        pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, -1, size, True)
    else:
        pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, size, -1, True)
    pix = pix.apply_embedded_orientation() or pix
    width, height = pix.get_width(), pix.get_height()
    side = min(width, height)
    if width != height:
        pix = pix.new_subpixbuf((width - side) // 2, (height - side) // 2, side, side)
    if side != size:
        pix = pix.scale_simple(size, size, GdkPixbuf.InterpType.BILINEAR)
    return pix


def avatar(path, size, fallback="nekos-fox"):
    """A profile picture, `size` pixels across, cut round. A picture with
    see-through corners (the Nekos fox) is shown as it is."""
    try:
        pix = square_pixbuf(path, size)
    except (GLib.Error, TypeError):
        return icon(fallback, size)
    if pix.get_has_alpha() and pix.get_pixels()[3] < 16:
        return Gtk.Image.new_from_pixbuf(pix)
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    paint = cairo.Context(surface)
    paint.arc(size / 2.0, size / 2.0, size / 2.0, 0, 2 * math.pi)
    paint.clip()
    Gdk.cairo_set_source_pixbuf(paint, pix, 0, 0)
    paint.paint()
    return Gtk.Image.new_from_surface(surface)


def dropdown(text, handler, tooltip=None):
    """A button that shows the current choice with a small arrow; `handler`
    opens the list. Returns (button, the label to change)."""
    widget = Gtk.Button()
    widget.get_style_context().add_class("nk-btn")
    inner = Gtk.Box(spacing=10)
    shown = label(text, ellipsize=True)
    inner.pack_start(shown, True, True, 0)
    inner.pack_end(Gtk.Image.new_from_icon_name("pan-down-symbolic", Gtk.IconSize.MENU), False, False, 0)
    widget.add(inner)
    widget.connect("clicked", handler)
    if tooltip:
        widget.set_tooltip_text(tooltip)
    return widget, shown


def square_pixbuf(path, size):
    """The middle of a picture as a square of `size` pixels (the way a profile
    picture is cut). Raises GLib.Error if the file is not a picture."""
    _kind, width, height = GdkPixbuf.Pixbuf.get_file_info(path)
    if not width or not height:
        raise GLib.Error("not a picture")
    # Read it small: the shorter side becomes `size`.
    if width >= height:
        pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, -1, size, True)
    else:
        pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, size, -1, True)
    pix = pix.apply_embedded_orientation() or pix
    width, height = pix.get_width(), pix.get_height()
    side = min(width, height)
    if width != height:
        pix = pix.new_subpixbuf((width - side) // 2, (height - side) // 2, side, side)
    if side != size:
        pix = pix.scale_simple(size, size, GdkPixbuf.InterpType.BILINEAR)
    return pix


def avatar(path, size, fallback="nekos-fox"):
    """A profile picture, `size` pixels across, cut round. A picture with
    see-through corners (the Nekos fox) is shown as it is."""
    try:
        pix = square_pixbuf(path, size)
    except (GLib.Error, TypeError):
        return icon(fallback, size)
    if pix.get_has_alpha() and pix.get_pixels()[3] < 16:
        return Gtk.Image.new_from_pixbuf(pix)
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32, size, size)
    paint = cairo.Context(surface)
    paint.arc(size / 2.0, size / 2.0, size / 2.0, 0, 2 * math.pi)
    paint.clip()
    Gdk.cairo_set_source_pixbuf(paint, pix, 0, 0)
    paint.paint()
    return Gtk.Image.new_from_surface(surface)


def dropdown(text, handler, tooltip=None):
    """A button that shows the current choice with a small arrow; `handler`
    opens the list. Returns (button, the label to change)."""
    widget = Gtk.Button()
    widget.get_style_context().add_class("nk-btn")
    inner = Gtk.Box(spacing=10)
    shown = label(text, ellipsize=True)
    inner.pack_start(shown, True, True, 0)
    inner.pack_end(Gtk.Image.new_from_icon_name("pan-down-symbolic", Gtk.IconSize.MENU), False, False, 0)
    widget.add(inner)
    widget.connect("clicked", handler)
    if tooltip:
        widget.set_tooltip_text(tooltip)
    return widget, shown


def button(text, *classes, handler=None, tooltip=None):
    widget = Gtk.Button(label=text)
    ctx = widget.get_style_context()
    for name in classes or ("nk-btn",):
        ctx.add_class(name)
    if handler:
        widget.connect("clicked", handler)
    if tooltip:
        widget.set_tooltip_text(tooltip)
    return widget
