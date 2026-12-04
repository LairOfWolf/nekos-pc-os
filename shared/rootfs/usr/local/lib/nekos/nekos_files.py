"""File handling shared by Neko PC (the file manager) and the Nekos desktop.

What is in here:

    Menu            right-click menus in the Nekos look
    ask_text ...    small dialogs in the Nekos look (name, yes/no, message)
    Job             copy / move / delete / Bin / restore, with a progress window
                    like the Windows 7 one and its three-way "same name" question
    Clipboard       cut / copy / paste of files between Nekos programs (and
                    pasting what other file managers copied)
    icons, sizes, dates, "New folder (2)" style names, opening files

Programs call apply_css() once, after nekos_ui.apply_css().
"""
import os
import queue
import re
import shutil
import stat
import threading
import time

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("Gdk", "3.0")
from gi.repository import Gdk, GdkPixbuf, Gio, GLib, Gtk, Pango  # noqa: E402

import nekos_ui as ui  # noqa: E402
from nekos_ui import label  # noqa: E402

CSS = b"""
menu.nk-popup { background-color: #101a30; border: 1px solid rgba(110,160,255,0.38); padding: 5px;
    border-radius: 0; }
menu.nk-popup menuitem { padding: 6px 12px 6px 8px; border-radius: 5px; color: #e8f0ff; min-width: 170px; }
menu.nk-popup menuitem label { color: #e8f0ff; }
menu.nk-popup menuitem image { color: #9fb6da; }
menu.nk-popup menuitem, menu.nk-popup menuitem:hover { background-image: none; border: none; box-shadow: none;
    text-shadow: none; }
menu.nk-popup menuitem:hover { background-color: rgba(47,217,230,0.20); }
menu.nk-popup menuitem:hover label, menu.nk-popup menuitem:hover image { color: #ffffff; }
menu.nk-popup menuitem:disabled label, menu.nk-popup menuitem:disabled image { color: #55647f; }
menu.nk-popup menuitem arrow { color: #8a9bb8; min-width: 12px; min-height: 12px; }
menu.nk-popup menuitem check, menu.nk-popup menuitem radio { color: #2fd9e6; background-image: none;
    background-color: transparent; border: none; box-shadow: none; min-width: 14px; min-height: 14px;
    margin-right: 6px; }
menu.nk-popup separator { background-color: rgba(255,255,255,0.10); margin: 4px 6px; min-height: 1px; }

dialog.nk, window.nk-dialog { background-color: #0b1220; color: #d7e3f7; }
dialog.nk box, dialog.nk .dialog-action-area { background-color: transparent; }
.nk entry selection, .nk label selection { background-color: #17a9b6; color: #ffffff; }
.nk-dialog .nk-choice { background-color: #0e1629; border: 1px solid rgba(255,255,255,0.10);
    border-radius: 8px; padding: 10px 14px; }
.nk-dialog .nk-choice:hover { background-color: #15203a; border-color: rgba(47,217,230,0.55); }
.nk-dialog .nk-choice-title { font-size: 11pt; font-weight: 600; color: #7beaf2; }
.nk checkbutton label { color: #c5d1e6; }
.nk checkbutton check { background-image: none; background-color: #121c33; border: 1px solid rgba(255,255,255,0.28);
    border-radius: 3px; min-width: 15px; min-height: 15px; box-shadow: none; color: #2fd9e6; }
.nk checkbutton check:checked { border-color: #2fd9e6; }
.nk expander title label { color: #9fb6da; }
.nk expander arrow { color: #9fb6da; }

/* The transfer bar: Windows 7 green glass on the dark surface. */
.nk progressbar.nk-transfer trough { min-height: 16px; background-image: none; background-color: #17223b;
    border: 1px solid rgba(255,255,255,0.22); border-radius: 3px; box-shadow: none; padding: 0; }
.nk progressbar.nk-transfer progress { min-height: 14px; border: 1px solid #1c9a34; border-radius: 2px;
    background-color: #2bc24a;
    background-image: linear-gradient(to bottom, #d2f7d6 0%, #7fe391 44%, #22bd40 50%, #3fd35b 100%);
    box-shadow: inset 0 1px rgba(255,255,255,0.55); margin: 0; }
"""

_applied = False
IO = Gio.io_error_quark()
NOFOLLOW = Gio.FileQueryInfoFlags.NOFOLLOW_SYMLINKS


def apply_css():
    global _applied
    if _applied:
        return
    provider = Gtk.CssProvider()
    provider.load_from_data(CSS)
    Gtk.StyleContext.add_provider_for_screen(
        Gdk.Screen.get_default(), provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION + 3)
    _applied = True


# --- words and numbers --------------------------------------------------------------
def fmt_size(count):
    """A size the way Windows shows it (1 GB = 1024 MB, three figures), so the
    same drive or file reads the same in both systems on a dual-boot PC."""
    value = float(count)
    for unit in ("bytes", "KB", "MB", "GB", "TB", "PB"):
        if value < 1024 or unit == "PB":
            break
        value /= 1024
    if unit == "bytes":
        return "%d bytes" % count
    if value >= 100:
        return "%.0f %s" % (value, unit)
    if value >= 10:
        return "%.1f %s" % (value, unit)
    return "%.2f %s" % (value, unit)


def fmt_date(stamp):
    """A date and time as the taskbar clock writes them: 4/12/2026 7:05 PM."""
    if not stamp:
        return ""
    try:
        return time.strftime("%-d/%m/%Y %-I:%M %p", time.localtime(stamp))
    except (ValueError, OSError, OverflowError):
        return ""


def plural(count, one, many=None):
    return "%d %s" % (count, one if count == 1 else (many or one + "s"))


_digits = re.compile(r"(\d+)")


def natural_key(text):
    """Sort key that puts "file 2" before "file 10", ignoring upper/lower case."""
    return [int(part) if part.isdigit() else part.lower() for part in _digits.split(text or "")]


def split_ext(name):
    """("photo", ".jpg"); a leading dot or a folder name has no extension."""
    stem, ext = os.path.splitext(name)
    if not stem or len(ext) > 8:
        return name, ""
    if stem.endswith(".tar") and ext:
        return stem[:-4], ".tar" + ext
    return stem, ext


def free_name(folder, wanted, style="number"):
    """A name that is not taken in `folder` (a Gio.File), as Windows makes them:
    "New folder", "New folder (2)" ... or, for a copy made next to its original,
    "photo - Copy.jpg", "photo - Copy (2).jpg"."""
    stem, ext = split_ext(wanted)
    if style == "copy":
        stem += " - Copy"
        candidate = stem + ext
    else:
        candidate = wanted
    number = 2
    while folder.get_child(candidate).query_exists(None):
        candidate = "%s (%d)%s" % (stem, number, ext)
        number += 1
    return candidate


def is_trash(gfile):
    return gfile is not None and gfile.get_uri_scheme() == "trash"


def place_name(gfile):
    """What to call a folder in titles and "from ... to ..." lines."""
    if gfile is None:
        return "Neko PC"
    if is_trash(gfile):
        return "Bin" if gfile.get_uri().rstrip("/") == "trash:" else (gfile.get_basename() or "Bin")
    path = gfile.get_path()
    if path == "/":
        return "Nekos OS (System)"
    try:
        mount = gfile.find_enclosing_mount(None)
        if mount is not None and mount.get_root().equal(gfile):
            return mount.get_name()
    except GLib.Error:
        pass
    if path == GLib.get_home_dir():
        return "Home"
    return gfile.get_basename() or gfile.get_uri()


# --- icons and picture previews ---------------------------------------------------------
_icons = {}


def load_icon(gicon, size, fallback="text-x-generic"):
    """A Gio icon (or an icon name) as a picture of `size` pixels, kept for reuse."""
    if isinstance(gicon, str):
        gicon = Gio.ThemedIcon.new_with_default_fallbacks(gicon)
    key = (gicon.to_string() if gicon is not None else fallback, size)
    if key in _icons:
        return _icons[key]
    theme = Gtk.IconTheme.get_default()
    pix = None
    try:
        if gicon is not None:
            found = theme.lookup_by_gicon(gicon, size, Gtk.IconLookupFlags.FORCE_SIZE)
            if found is not None:
                pix = found.load_icon()
        if pix is None:
            pix = theme.load_icon(fallback, size, Gtk.IconLookupFlags.FORCE_SIZE)
    except GLib.Error:
        try:
            pix = theme.load_icon("text-x-generic", size, Gtk.IconLookupFlags.FORCE_SIZE)
        except GLib.Error:
            pix = None
    _icons[key] = pix
    return pix


class Previews:
    """Makes small previews of pictures in the background, one at a time."""
    LIMIT = 40 * 1024 * 1024

    def __init__(self):
        self.jobs = queue.Queue()
        self.thread = None

    def want(self, path, size, deliver, *data):
        """Ask for a preview of the picture at `path`; deliver(pixbuf, *data) is
        called later in the main loop."""
        self.jobs.put((path, size, deliver, data))
        if self.thread is None or not self.thread.is_alive():
            self.thread = threading.Thread(target=self.work, daemon=True)
            self.thread.start()

    def clear(self):
        try:
            while True:
                self.jobs.get_nowait()
        except queue.Empty:
            pass

    def work(self):
        while True:
            try:
                path, size, deliver, data = self.jobs.get(timeout=20)
            except queue.Empty:
                return
            try:
                if os.path.getsize(path) > self.LIMIT:
                    continue
                pix = GdkPixbuf.Pixbuf.new_from_file_at_scale(path, size, size, True)
                turned = pix.apply_embedded_orientation()
                if turned is not None:
                    pix = turned
                if pix.get_width() > size or pix.get_height() > size:
                    scale = min(size / pix.get_width(), size / pix.get_height())
                    pix = pix.scale_simple(max(1, int(pix.get_width() * scale)), max(1, int(pix.get_height() * scale)),
                                           GdkPixbuf.InterpType.BILINEAR)
            except (GLib.Error, OSError):
                continue
            GLib.idle_add(deliver, pix, *data)


# --- right-click menus ----------------------------------------------------------------
class Menu:
    """A right-click menu in the Nekos look.

        menu = Menu()
        menu.item("Open", handler, icon="document-open")
        view = menu.sub("View")
        view.radio("Large icons", is_large, handler)
        menu.sep()
        menu.popup(event)
    """

    def __init__(self):
        self.menu = Gtk.Menu()
        self.menu.get_style_context().add_class("nk-popup")
        self.menu.set_reserve_toggle_size(False)
        self.count = 0
        self.pending_sep = False

    def _row(self, text, icon):
        row = Gtk.Box(spacing=10)
        picture = Gtk.Image.new_from_icon_name(icon, Gtk.IconSize.MENU) if icon else Gtk.Image()
        picture.set_size_request(16, 16)
        picture.set_pixel_size(16)
        row.pack_start(picture, False, False, 0)
        row.pack_start(Gtk.Label(label=text, xalign=0.0), True, True, 0)
        return row

    def _add(self, entry):
        if self.pending_sep and self.count:
            self.menu.append(Gtk.SeparatorMenuItem())
        self.pending_sep = False
        self.menu.append(entry)
        self.count += 1
        return entry

    def item(self, text, handler=None, icon=None, enabled=True):
        entry = Gtk.MenuItem()
        entry.add(self._row(text, icon))
        entry.set_sensitive(enabled and handler is not None)
        if handler is not None:
            entry.connect("activate", lambda _e: handler())
        return self._add(entry)

    def check(self, text, active, handler, radio=False):
        entry = Gtk.CheckMenuItem(label=text)
        entry.set_draw_as_radio(radio)
        entry.set_active(bool(active))
        entry.connect("activate", lambda e: handler(e.get_active()))
        return self._add(entry)

    def radio(self, text, active, handler):
        """One of a set of choices; handler() is called when it is picked."""
        return self.check(text, active, lambda _on: handler(), radio=True)

    def sub(self, text, icon=None):
        entry = Gtk.MenuItem()
        entry.add(self._row(text, icon))
        child = Menu()
        entry.set_submenu(child.menu)
        self._add(entry)
        return child

    def sep(self):
        self.pending_sep = True

    def popup(self, event=None, widget=None, below=None):
        """Open at the mouse pointer, or as a drop-down under the widget `below`."""
        self.menu.show_all()
        if widget is not None:
            self.menu.attach_to_widget(widget, None)
        if below is not None:
            self.menu.set_size_request(below.get_allocated_width(), -1)
            self.menu.popup_at_widget(below, Gdk.Gravity.SOUTH_WEST, Gdk.Gravity.NORTH_WEST, None)
        elif event is not None:
            self.menu.popup_at_pointer(event)
        else:
            self.menu.popup_at_pointer(None)


# --- small dialogs -------------------------------------------------------------------
class Dialog(Gtk.Dialog):
    """A dialog in the Nekos look: a heading, optional detail, then buttons.
    `buttons` is a list of (text, response, style) with style "primary",
    "danger" or None; the last one is the default (Enter)."""

    def __init__(self, parent, title, heading=None, detail=None, buttons=(), icon=None, width=440):
        super().__init__(title=title, transient_for=parent, modal=True)
        self.set_resizable(False)
        self.set_default_size(width, -1)
        if parent is None:
            self.set_position(Gtk.WindowPosition.CENTER)
            self.set_keep_above(True)
        ctx = self.get_style_context()
        ctx.add_class("nk")
        ctx.add_class("nk-dialog")
        ui.apply_css()
        apply_css()
        area = self.get_content_area()
        area.set_border_width(0)
        self.body = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.body.set_border_width(20)
        area.pack_start(self.body, True, True, 0)
        if heading:
            top = Gtk.Box(spacing=14)
            if icon:
                picture = ui.icon(icon, 40)
                picture.set_valign(Gtk.Align.START)
                top.pack_start(picture, False, False, 0)
            words = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=6)
            head = label(heading, "nk-head", wrap=True)
            head.set_max_width_chars(48)
            words.pack_start(head, False, False, 0)
            if detail:
                more = label(detail, "nk-dim", wrap=True)
                more.set_max_width_chars(56)
                words.pack_start(more, False, False, 0)
            top.pack_start(words, True, True, 0)
            self.body.pack_start(top, False, False, 0)
        self.row = Gtk.Box(spacing=10)
        self.row.set_halign(Gtk.Align.END)
        self.row.set_margin_top(8)
        last = None
        for text, response, style in buttons:
            classes = ["nk-btn"]
            if style == "primary":
                classes.append("nk-primary")
            elif style == "danger":
                classes.append("nk-danger")
            button = ui.button(text, *classes, handler=lambda _b, r=response: self.finish(r))
            button.set_can_default(True)
            self.row.pack_start(button, False, False, 0)
            last = button
        self.body.pack_end(self.row, False, False, 0)
        self.default_button = last
        self.result = None

    def finish(self, value):
        """Close the dialog with `value` as its answer."""
        self.result = value
        self.response(Gtk.ResponseType.OK)

    def ask(self):
        """Show the dialog and wait. Returns the answer of the button that was
        pressed, or None if the dialog was closed some other way."""
        self.show_all()
        if self.default_button is not None:
            self.default_button.grab_default()
        self.run()
        self.destroy()
        return self.result


def message(parent, heading, detail=None, icon="dialog-warning"):
    Dialog(parent, "Neko PC", heading, detail, [("OK", Gtk.ResponseType.OK, "primary")], icon=icon).ask()


def confirm(parent, heading, detail=None, yes="Yes", danger=False, icon="dialog-question"):
    answer = Dialog(parent, "Neko PC", heading, detail,
                    [("Cancel", Gtk.ResponseType.CANCEL, None),
                     (yes, Gtk.ResponseType.OK, "danger" if danger else "primary")], icon=icon).ask()
    return answer == Gtk.ResponseType.OK


def ask_text(parent, title, heading, initial="", ok="OK", select_stem=False):
    """Ask for a name. Returns the text, or None if cancelled or left empty."""
    dialog = Dialog(parent, title, heading, None,
                    [("Cancel", Gtk.ResponseType.CANCEL, None), (ok, Gtk.ResponseType.OK, "primary")])
    entry = Gtk.Entry()
    entry.set_text(initial)
    entry.set_activates_default(False)
    entry.connect("activate", lambda _e: dialog.finish(Gtk.ResponseType.OK))
    dialog.body.pack_start(entry, False, False, 0)
    dialog.show_all()
    entry.grab_focus()
    if select_stem:
        stem, _ext = split_ext(initial)
        entry.select_region(0, len(stem))
    dialog.run()
    text = entry.get_text().strip()
    dialog.destroy()
    if dialog.result != Gtk.ResponseType.OK or not text:
        return None
    return text


def bad_name(text):
    """Why a file name cannot be used, or None if it is fine."""
    if "/" in text:
        return "A name cannot contain the character / ."
    if text in (".", ".."):
        return "That name is reserved."
    if len(text.encode("utf-8")) > 255:
        return "That name is too long."
    return None


# --- file clipboard ---------------------------------------------------------------------
class Clipboard:
    """Cut / copy / paste of files. The list is put on the clipboard as text in
    the form other file managers also understand, so files can be passed
    between Neko PC windows, the desktop and other programs."""
    MARK = "x-special/nautilus-clipboard"
    OTHER = "x-special/gnome-copied-files"

    def __init__(self):
        self.board = Gtk.Clipboard.get(Gdk.SELECTION_CLIPBOARD)

    def put(self, files, cut=False):
        lines = [self.MARK, "cut" if cut else "copy"] + [f.get_uri() for f in files]
        self.board.set_text("\n".join(lines) + "\n", -1)
        self.board.store()

    def read(self):
        """([Gio.File, ...], was_cut) of what is on the clipboard; ([], False) if no files."""
        text = None
        try:
            data = self.board.wait_for_contents(Gdk.Atom.intern(self.OTHER, False))
            if data is not None and data.get_data():
                text = data.get_data().decode("utf-8", "replace")
                lines = [line for line in text.replace("\r", "").split("\n") if line]
                if lines and lines[0] in ("cut", "copy"):
                    return [Gio.File.new_for_uri(u) for u in lines[1:]], lines[0] == "cut"
        except (GLib.Error, ValueError):
            pass
        text = self.board.wait_for_text()
        if not text:
            return [], False
        lines = [line for line in text.replace("\r", "").split("\n") if line]
        if len(lines) >= 3 and lines[0] == self.MARK and lines[1] in ("cut", "copy"):
            return [Gio.File.new_for_uri(u) for u in lines[2:]], lines[1] == "cut"
        return [], False

    def has_files(self):
        return bool(self.read()[0])

    def clear(self):
        self.board.set_text("", -1)


# --- opening things -----------------------------------------------------------------------
def open_with_dialog(parent, gfile):
    try:
        info = gfile.query_info("standard::content-type", Gio.FileQueryInfoFlags.NONE, None)
        kind = info.get_content_type()
    except GLib.Error:
        kind = "application/octet-stream"
    chooser = Gtk.AppChooserDialog.new_for_content_type(parent, Gtk.DialogFlags.MODAL, kind)
    chooser.set_heading("Choose a program to open \"%s\"" % (gfile.get_basename() or ""))
    app = chooser.get_app_info() if chooser.run() == Gtk.ResponseType.OK else None
    chooser.destroy()
    if app is not None:
        try:
            app.launch([gfile], None)
        except GLib.Error as err:
            message(parent, "That could not be opened.", err.message)


def trusted_launcher(path):
    """True for a shortcut (.desktop file) that may be started without asking:
    one marked as a program, as the shortcuts Nekos OS makes are, or one that
    belongs to the system. A shortcut that arrived as a download is neither."""
    return os.access(path, os.X_OK) or not os.access(path, os.W_OK)


def launcher_facts(path):
    """(name, icon) a trusted shortcut shows itself with, or None."""
    if not path or not trusted_launcher(path):
        return None
    try:
        app = Gio.DesktopAppInfo.new_from_filename(path)
    except (GLib.Error, TypeError):
        return None
    if app is None:
        return None
    return app.get_name(), app.get_icon()


def kind_text(content_type, name):
    """What kind of file this is, in words: "PNG image", or "DAT File" for a
    kind the system has no name for."""
    if content_type and not Gio.content_type_is_unknown(content_type):
        return Gio.content_type_get_description(content_type) or "File"
    ext = split_ext(name)[1]
    return "%s File" % ext[1:].upper() if len(ext) > 1 else "File"


NO_LABEL = re.compile(r"^[\d.,]+\s+\S+ Volume$")     # the made-up name of a drive without one


def drive_name(name):
    """A drive nobody named is called what Windows would call it."""
    return "USB Drive" if NO_LABEL.match(name or "") else name


def is_removable(volume):
    """True for a drive that is plugged in from outside: a USB stick, an external disk, a disc."""
    drive = volume.get_drive()
    if drive is not None and (drive.is_removable() or drive.is_media_removable() or drive.can_eject()):
        return True
    device = volume.get_identifier(Gio.VOLUME_IDENTIFIER_KIND_UNIX_DEVICE)
    try:
        return "/usb" in os.path.realpath("/sys/class/block/%s" % os.path.basename(os.path.realpath(device)))
    except (OSError, TypeError):
        return False


def open_file(parent, gfile):
    """Open a file with the program set for its kind (not for folders)."""
    path = gfile.get_path()
    if path and path.endswith(".desktop"):
        try:
            app = Gio.DesktopAppInfo.new_from_filename(path)
        except (GLib.Error, TypeError):
            app = None
        if app is not None:
            if not trusted_launcher(path):
                # A shortcut can start anything while looking like something else.
                if not confirm(parent, "Open the shortcut \"%s\"?" % (app.get_name() or gfile.get_basename()),
                               "This shortcut has not been used on this PC before. It starts:\n\n%s\n\n"
                               "Only open it if you know where it came from." % (app.get_commandline() or ""),
                               yes="Open", icon="dialog-warning"):
                    return
                try:
                    os.chmod(path, os.stat(path).st_mode | 0o100)
                except OSError:
                    pass
            try:
                app.launch([], None)
            except GLib.Error as err:
                message(parent, "That could not be opened.", err.message)
            return
    try:
        context = Gdk.Display.get_default().get_app_launch_context()
        Gio.AppInfo.launch_default_for_uri(gfile.get_uri(), context)
    except GLib.Error:
        open_with_dialog(parent, gfile)


PICTURE_ENDINGS = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif")


def is_picture(name):
    return (name or "").lower().endswith(PICTURE_ENDINGS)


def set_wallpaper(path):
    """Make that picture the desktop wallpaper (see nekos-wallpaper)."""
    return spawn(["nekos-wallpaper", path])


def spawn(args):
    try:
        Gio.Subprocess.new(args, Gio.SubprocessFlags.NONE)
        return True
    except GLib.Error:
        return False


# --- copy, move, delete: the work and its window ---------------------------------------------
class Cancelled(Exception):
    pass


class Job:
    """One file operation with a progress window.

        Job(parent, "copy", files, dest_folder, done=callback).start()
        Job(parent, "move", files, dest_folder).start()
        Job(parent, "trash", files).start()          into the Bin
        Job(parent, "delete", files).start()         for good (ask first!)
        Job(parent, "restore", bin_files).start()    out of the Bin, back where they were
        Job(parent, "empty").start()                 empty the Bin

    The work runs on its own thread; the window appears if it takes more than a
    moment. done() is called in the main loop when it has finished or stopped.
    """
    WORDS = {
        "copy": ("Copying", "Copy"),
        "move": ("Moving", "Move"),
        "trash": ("Moving to the Bin", "Bin"),
        "delete": ("Deleting", "Delete"),
        "restore": ("Restoring", "Restore"),
        "empty": ("Emptying the Bin", "Bin"),
    }

    def __init__(self, parent, kind, files=(), dest=None, done=None):
        self.parent = parent
        self.kind = kind
        self.files = list(files)
        self.dest = dest
        self.done = done
        self.cancellable = Gio.Cancellable()
        self.total_bytes = 0
        self.total_items = 0
        self.bytes_done = 0
        self.items_done = 0
        self.current = ""
        self.counted = False
        self.finished = False
        self.every = None           # answer to use for every later name clash
        self.skip_errors = False
        self.window = None
        self.started = 0.0
        self.rate = 0.0
        self.last_bytes = 0
        self.last_time = 0.0
        self.source_name = ""
        if self.files:
            parent_folder = self.files[0].get_parent()
            self.source_name = place_name(parent_folder) if parent_folder is not None else ""
        if kind in ("restore", "empty", "trash"):
            self.source_name = "Bin" if kind != "trash" else self.source_name

    asking = False              # a question is on screen

    # .. starting and finishing (main loop) ..
    def start(self):
        self.started = time.monotonic()
        self.last_time = self.started
        threading.Thread(target=self.work, daemon=True).start()
        GLib.timeout_add(120, self.tick)
        return self

    def tick(self):
        if self.finished:
            if self.window is not None:
                self.window.destroy()
                self.window = None
            if self.done is not None:
                self.done()
            return False
        now = time.monotonic()
        if self.window is None and not self.asking and now - self.started > 0.7:
            self.window = ProgressWindow(self)
            self.window.show_all()
        if now - self.last_time >= 1.0:
            speed = (self.bytes_done - self.last_bytes) / (now - self.last_time)
            self.rate = speed if self.rate == 0 else (self.rate * 0.7 + speed * 0.3)
            self.last_bytes = self.bytes_done
            self.last_time = now
        if self.window is not None:
            self.window.update()
        return True

    def cancel(self):
        self.cancellable.cancel()

    # .. questions put to the person (called from the worker, shown by the main loop) ..
    def ask(self, func, *args):
        ready = threading.Event()
        box = {}

        def show():
            # (the progress window does not open on top of a question)
            self.asking = True
            try:
                box["answer"] = func(*args)
            finally:
                self.asking = False
                self.started = time.monotonic()
                ready.set()
            return False

        GLib.idle_add(show)
        ready.wait()
        return box.get("answer")

    def window_parent(self):
        return self.window if self.window is not None else self.parent

    def ask_clash(self, source, target):
        return clash_dialog(self.window_parent(), self.kind, source, target)

    def ask_error(self, name, text):
        dialog = Dialog(self.window_parent(), self.WORDS[self.kind][1],
                        "\"%s\" could not be %s." % (name, {"copy": "copied", "move": "moved", "trash": "moved to the Bin",
                                                          "delete": "deleted", "restore": "restored",
                                                          "empty": "deleted"}[self.kind]),
                        text, [("Cancel", "cancel", None), ("Skip all", "all", None), ("Skip", "skip", "primary")],
                        icon="dialog-warning")
        answer = dialog.ask()
        return answer if answer in ("cancel", "all", "skip") else "cancel"

    def ask_no_bin(self, name):
        return confirm(self.window_parent(), "\"%s\" cannot go to the Bin." % name,
                       "This drive has no Bin. Delete it permanently instead? This cannot be undone.",
                       yes="Delete permanently", danger=True, icon="dialog-warning")

    # .. the work (worker thread) ..
    def check(self):
        if self.cancellable.is_cancelled():
            raise Cancelled()

    def problem(self, name, err):
        """Something could not be done: skip it, or stop everything."""
        if self.cancellable.is_cancelled() or err.matches(IO, Gio.IOErrorEnum.CANCELLED):
            raise Cancelled()
        if self.skip_errors:
            return
        answer = self.ask(self.ask_error, name, err.message)
        if answer == "all":
            self.skip_errors = True
        elif answer != "skip":
            raise Cancelled()

    def work(self):
        try:
            if self.kind in ("copy", "move"):
                self.transfer()
            elif self.kind == "trash":
                self.to_bin()
            elif self.kind == "delete":
                self.erase()
            elif self.kind == "restore":
                self.restore()
            elif self.kind == "empty":
                self.empty()
        except Cancelled:
            pass
        except GLib.Error as err:
            if not self.cancellable.is_cancelled():
                self.ask(message, self.parent, "The work stopped because of a problem.", err.message)
        finally:
            self.finished = True

    def measure(self, gfile):
        """Count the bytes and items under a file or folder."""
        self.check()
        try:
            info = gfile.query_info("standard::type,standard::size", NOFOLLOW, self.cancellable)
        except GLib.Error:
            return
        self.total_items += 1
        if info.get_file_type() == Gio.FileType.DIRECTORY:
            try:
                children = gfile.enumerate_children("standard::name", NOFOLLOW, self.cancellable)
            except GLib.Error:
                return
            while True:
                child = children.next_file(self.cancellable)
                if child is None:
                    break
                self.measure(gfile.get_child(child.get_name()))
            children.close(None)
        else:
            self.total_bytes += info.get_size()

    def transfer(self):
        moving = self.kind == "move"
        slow = []
        for source in self.files:
            self.check()
            name = source.get_basename()
            target = self.dest.get_child(name)
            if source.equal(target):
                if moving:
                    continue
                target = self.dest.get_child(free_name(self.dest, name, "copy"))
            elif self.dest.equal(source) or self.dest.has_prefix(source):
                self.ask(message, self.window_parent(), "\"%s\" cannot be put inside itself." % name,
                         "The destination folder is inside the folder being %s." % ("moved" if moving else "copied"))
                continue
            if moving and not target.query_exists(None):
                # On the same drive a move is only a rename: instant, nothing to count.
                try:
                    source.move(target, Gio.FileCopyFlags.NOFOLLOW_SYMLINKS | Gio.FileCopyFlags.NO_FALLBACK_FOR_MOVE,
                                self.cancellable, None)
                    continue
                except GLib.Error as err:
                    if err.matches(IO, Gio.IOErrorEnum.CANCELLED):
                        raise Cancelled()
            slow.append((source, target))
        for source, _target in slow:
            self.measure(source)
        self.counted = True
        for source, target in slow:
            self.put(source, target, moving)

    def put(self, source, target, moving):
        """Copy (or move) one file or folder to `target`, going into folders."""
        self.check()
        try:
            info = source.query_info("standard::type,standard::size,standard::display-name", NOFOLLOW, self.cancellable)
        except GLib.Error as err:
            self.problem(source.get_basename(), err)
            return
        self.current = info.get_display_name()
        if info.get_file_type() != Gio.FileType.DIRECTORY:
            self.put_file(source, target, moving, info.get_size())
            return
        try:
            target.make_directory(self.cancellable)
        except GLib.Error as err:
            if not err.matches(IO, Gio.IOErrorEnum.EXISTS):
                self.problem(self.current, err)
                return
            if target.query_file_type(NOFOLLOW, None) != Gio.FileType.DIRECTORY:
                self.problem(self.current, err)
                return
        try:
            children = source.enumerate_children("standard::name", NOFOLLOW, self.cancellable)
        except GLib.Error as err:
            self.problem(self.current, err)
            return
        names = []
        while True:
            child = children.next_file(self.cancellable)
            if child is None:
                break
            names.append(child.get_name())
        children.close(None)
        for name in names:
            self.put(source.get_child(name), target.get_child(name), moving)
        self.items_done += 1
        if moving:
            try:
                source.delete(self.cancellable)     # only succeeds once it is empty
            except GLib.Error:
                pass

    def put_file(self, source, target, moving, size):
        flags = Gio.FileCopyFlags.NOFOLLOW_SYMLINKS
        base = self.bytes_done

        def progress(current, _total, *_data):
            self.bytes_done = base + current

        while True:
            self.check()
            try:
                if moving:
                    try:
                        # Within one drive a move is only a change of name.
                        source.move(target, flags | Gio.FileCopyFlags.NO_FALLBACK_FOR_MOVE,
                                    self.cancellable, None)
                    except GLib.Error as err:
                        if not err.matches(IO, Gio.IOErrorEnum.NOT_SUPPORTED):
                            raise
                        # To another drive: copy it across, then remove the original.
                        self.copy_file(source, target, flags, progress)
                        source.delete(self.cancellable)
                else:
                    self.copy_file(source, target, flags, progress)
                break
            except GLib.Error as err:
                self.bytes_done = base
                if err.matches(IO, Gio.IOErrorEnum.CANCELLED):
                    raise Cancelled()
                if err.matches(IO, Gio.IOErrorEnum.EXISTS):
                    answer = self.every
                    if answer is None:
                        answer, for_all = self.ask(self.ask_clash, source, target)
                        if answer == "cancel":
                            self.cancel()
                            raise Cancelled()
                        if for_all:
                            self.every = answer
                    if answer == "replace":
                        flags |= Gio.FileCopyFlags.OVERWRITE
                        continue
                    if answer == "both":
                        folder = target.get_parent()
                        target = folder.get_child(free_name(folder, target.get_basename()))
                        continue
                    break                       # "skip": leave both as they are
                self.problem(source.get_basename(), err)
                break
        self.bytes_done = base + size
        self.items_done += 1

    def copy_file(self, source, target, flags, progress):
        """Copy one file. An ordinary file on this PC is copied a piece at a
        time, and each piece is made to reach the drive before the next one is
        counted. So the bar and the time left are true on a slow USB stick
        too, where the system would otherwise report "done" long before the
        stick has caught up, and the file is really there when the window
        closes."""
        src, dst = source.get_path(), target.get_path()
        try:
            plain = bool(src and dst) and stat.S_ISREG(os.lstat(src).st_mode)
        except OSError:
            plain = False
        if plain and os.path.lexists(dst):
            if not flags & Gio.FileCopyFlags.OVERWRITE:
                raise GLib.Error("A file of that name is already there.", GLib.quark_to_string(IO),
                                 Gio.IOErrorEnum.EXISTS)
            plain = stat.S_ISREG(os.lstat(dst).st_mode)
        if not plain:
            source.copy(target, flags, self.cancellable, progress)
            return
        # A file that replaces another is written beside it first, so the old
        # one is still whole if the copy is stopped half way.
        replacing = os.path.lexists(dst)
        part = os.path.join(os.path.dirname(dst), ".%s.part" % os.path.basename(dst)) if replacing else dst
        finished = False
        try:
            with open(src, "rb") as fin, open(part, "wb" if replacing else "xb") as fout:
                handle = fout.fileno()
                done = unsaved = 0
                batch = 8 << 20             # how much is written between two "reach the drive now"
                began = time.monotonic()
                while True:
                    self.check()
                    data = fin.read(1 << 20)
                    if not data:
                        break
                    fout.write(data)
                    done += len(data)
                    unsaved += len(data)
                    if unsaved >= batch:
                        fout.flush()
                        try:
                            os.fdatasync(handle)
                        except OSError:
                            pass
                        # About two of these a second, whatever the drive's speed.
                        took = max(time.monotonic() - began, 0.001)
                        batch = int(min(256 << 20, max(4 << 20, unsaved / took * 0.5)))
                        unsaved = 0
                        began = time.monotonic()
                        progress(done, 0)
                fout.flush()
                try:
                    os.fsync(handle)
                except OSError:
                    pass
            try:
                shutil.copystat(src, part)
            except OSError:
                pass
            if replacing:
                os.replace(part, dst)
            finished = True
        except OSError as err:
            raise GLib.Error(err.strerror or str(err), GLib.quark_to_string(IO), Gio.IOErrorEnum.FAILED)
        finally:
            if not finished:
                try:
                    os.remove(part)
                except OSError:
                    pass

    def to_bin(self):
        self.total_items = len(self.files)
        self.counted = True
        for gfile in self.files:
            self.check()
            self.current = gfile.get_basename() or ""
            try:
                gfile.trash(self.cancellable)
            except GLib.Error as err:
                if err.matches(IO, Gio.IOErrorEnum.NOT_SUPPORTED):
                    if self.ask(self.ask_no_bin, self.current):
                        self.remove_tree(gfile)
                else:
                    self.problem(self.current, err)
            self.items_done += 1

    def remove_tree(self, gfile):
        self.check()
        self.current = gfile.get_basename() or ""
        try:
            if not is_trash(gfile) and gfile.query_file_type(NOFOLLOW, None) == Gio.FileType.DIRECTORY:
                children = gfile.enumerate_children("standard::name", NOFOLLOW, self.cancellable)
                names = []
                while True:
                    child = children.next_file(self.cancellable)
                    if child is None:
                        break
                    names.append(child.get_name())
                children.close(None)
                for name in names:
                    self.remove_tree(gfile.get_child(name))
            gfile.delete(self.cancellable)
        except GLib.Error as err:
            self.problem(self.current, err)
        self.items_done += 1

    def erase(self):
        for gfile in self.files:
            if is_trash(gfile):
                self.total_items += 1
            else:
                self.measure(gfile)
        self.counted = True
        for gfile in self.files:
            self.remove_tree(gfile)

    def empty(self):
        root = Gio.File.new_for_uri("trash:///")
        children = root.enumerate_children("standard::name", NOFOLLOW, self.cancellable)
        names = []
        while True:
            child = children.next_file(self.cancellable)
            if child is None:
                break
            names.append(child.get_name())
        children.close(None)
        self.total_items = len(names)
        self.counted = True
        for name in names:
            self.check()
            self.current = name
            try:
                root.get_child(name).delete(self.cancellable)
            except GLib.Error as err:
                self.problem(name, err)
            self.items_done += 1

    def restore(self):
        self.total_items = len(self.files)
        self.counted = True
        for gfile in self.files:
            self.check()
            try:
                info = gfile.query_info("trash::orig-path,standard::display-name", NOFOLLOW, self.cancellable)
                where = info.get_attribute_byte_string("trash::orig-path")
                self.current = info.get_display_name()
                if not where:
                    raise GLib.Error("The place it came from is not known.")
                target = Gio.File.new_for_path(where)
                folder = target.get_parent()
                if folder is not None and not folder.query_exists(None):
                    folder.make_directory_with_parents(self.cancellable)
                if target.query_exists(None):
                    target = folder.get_child(free_name(folder, target.get_basename()))
                gfile.move(target, Gio.FileCopyFlags.NOFOLLOW_SYMLINKS, self.cancellable, None)
            except GLib.Error as err:
                self.problem(gfile.get_basename() or "", err)
            self.items_done += 1

    # .. numbers for the window ..
    def fraction(self):
        if self.total_bytes > 0:
            return min(1.0, self.bytes_done / self.total_bytes)
        if self.total_items > 0:
            return min(1.0, self.items_done / self.total_items)
        return 0.0

    def remaining_text(self):
        if not self.counted:
            return "Discovering items..."
        if self.total_bytes <= 0 or self.rate <= 0:
            return "Working..."
        seconds = (self.total_bytes - self.bytes_done) / self.rate
        if seconds < 5:
            return "A few seconds remaining"
        if seconds < 60:
            return "About %d seconds remaining" % (int(seconds / 5 + 1) * 5)
        if seconds < 3600:
            minutes = int(seconds / 60 + 0.5)
            return "About %s remaining" % plural(minutes, "minute")
        hours = seconds / 3600
        return "About %.1f hours remaining" % hours


class ProgressWindow(Gtk.Window):
    """The window a Job shows while it works, laid out like the Windows 7 one:
    what is happening to how much, from where to where, a green bar, the time
    left, and under "More details" the current name, what is left and the speed."""

    def __init__(self, job):
        doing = Job.WORDS[job.kind][0]
        super().__init__(title=doing + "...")
        self.job = job
        self.set_default_size(470, -1)
        self.set_resizable(False)
        self.set_type_hint(Gdk.WindowTypeHint.DIALOG)
        self.set_icon_name("nekos-pc")
        if job.parent is not None:
            self.set_transient_for(job.parent)
        else:
            self.set_position(Gtk.WindowPosition.CENTER)
        ctx = self.get_style_context()
        ctx.add_class("nk")
        ctx.add_class("nk-dialog")
        ui.apply_css()
        apply_css()
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
        box.set_border_width(20)
        self.add(box)
        self.head = label(doing + "...", "nk-head")
        box.pack_start(self.head, False, False, 0)
        self.route = label("", "nk-dim", ellipsize=True)
        self.route.set_use_markup(True)
        box.pack_start(self.route, False, False, 0)
        self.bar = Gtk.ProgressBar()
        self.bar.get_style_context().add_class("nk-transfer")
        self.bar.set_margin_top(6)
        box.pack_start(self.bar, False, False, 0)
        self.left = label("Discovering items...", "nk-dim")
        box.pack_start(self.left, False, False, 0)

        more = Gtk.Expander(label="More details")
        more.set_margin_top(4)
        grid = Gtk.Grid(column_spacing=14, row_spacing=4)
        grid.set_margin_top(6)
        grid.set_margin_start(4)
        self.values = {}
        for row, name in enumerate(("Name", "Items remaining", "Speed")):
            grid.attach(label(name + ":", "nk-dim", "nk-small"), 0, row, 1, 1)
            value = label("", "nk-small", ellipsize=True)
            value.set_hexpand(True)
            value.set_max_width_chars(44)
            grid.attach(value, 1, row, 1, 1)
            self.values[name] = value
        more.add(grid)
        more.connect("notify::expanded", lambda *_a: self.resize(470, 1))
        box.pack_start(more, False, False, 0)

        foot = Gtk.Box()
        foot.set_margin_top(6)
        self.stop = ui.button("Cancel", "nk-btn", handler=self.on_cancel)
        foot.pack_end(self.stop, False, False, 0)
        box.pack_start(foot, False, False, 0)
        self.connect("delete-event", self.on_close)
        self.update()

    def on_cancel(self, _button):
        self.stop.set_sensitive(False)
        self.left.set_text("Cancelling...")
        self.job.cancel()

    def on_close(self, *_args):
        self.on_cancel(None)
        return True

    def update(self):
        job = self.job
        doing = Job.WORDS[job.kind][0]
        if job.counted and job.total_items:
            amount = plural(job.total_items, "item")
            if job.total_bytes:
                amount += " (%s)" % fmt_size(job.total_bytes)
            self.head.set_text("%s %s" % (doing, amount))
        esc = GLib.markup_escape_text
        if job.kind in ("copy", "move") and job.dest is not None:
            self.route.set_markup("from <b>%s</b> to <b>%s</b>" % (esc(job.source_name), esc(place_name(job.dest))))
        elif job.source_name:
            self.route.set_markup("from <b>%s</b>" % esc(job.source_name))
        if job.counted:
            self.bar.set_fraction(job.fraction())
            if self.stop.get_sensitive():
                self.left.set_text(job.remaining_text())
        else:
            self.bar.pulse()
        self.values["Name"].set_text(job.current)
        left = max(0, job.total_items - job.items_done)
        text = str(left)
        if job.total_bytes:
            text += " (%s)" % fmt_size(max(0, job.total_bytes - job.bytes_done))
        self.values["Items remaining"].set_text(text if job.counted else "")
        self.values["Speed"].set_text("%s/second" % fmt_size(job.rate) if job.rate > 0 else "")


def _facts(gfile):
    """(size text, date text) of a file, for the "same name" question."""
    try:
        info = gfile.query_info("standard::size,time::modified", NOFOLLOW, None)
        return fmt_size(info.get_size()), fmt_date(info.get_attribute_uint64("time::modified"))
    except GLib.Error:
        return "", ""


def clash_dialog(parent, kind, source, target):
    """There is already a file with this name: the three Windows 7 choices.
    Returns (answer, for_all) with answer "replace", "skip", "both" or "cancel"."""
    moving = kind == "move"
    verb = "Move" if moving else "Copy"
    name = target.get_basename() or ""
    folder = target.get_parent()
    dialog = Dialog(parent, "%s File" % verb, "There is already a file with the same name in this location.",
                    "Click the file you want to keep.", [("Cancel", "cancel", None)], width=520)
    box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
    new_size, new_date = _facts(source)
    old_size, old_date = _facts(target)
    other = free_name(folder, name) if folder is not None else name
    choices = (
        ("replace", "%s and Replace" % verb,
         "Replace the file in the destination folder with the file you are %s:" % ("moving" if moving else "copying"),
         "%s\nSize: %s\nDate modified: %s" % (name, new_size, new_date)),
        ("skip", "Don't %s" % verb.lower(),
         "No files will be changed. Leave this file in the destination folder:",
         "%s\nSize: %s\nDate modified: %s" % (name, old_size, old_date)),
        ("both", "%s, but keep both files" % verb,
         "The file you are %s will be renamed \"%s\"" % ("moving" if moving else "copying", other), None),
    )
    for answer, title, text, facts in choices:
        button = Gtk.Button()
        button.get_style_context().add_class("nk-choice")
        inner = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=3)
        inner.pack_start(label(title, "nk-choice-title"), False, False, 0)
        inner.pack_start(label(text, "nk-small", wrap=True), False, False, 0)
        if facts:
            inner.pack_start(label(facts, "nk-dim", "nk-small"), False, False, 0)
        button.add(inner)
        button.connect("clicked", lambda _b, a=answer: dialog.finish(a))
        box.pack_start(button, False, False, 0)
    every = Gtk.CheckButton(label="Do this for every file with the same name")
    box.pack_start(every, False, False, 0)
    dialog.body.pack_start(box, False, False, 0)
    dialog.show_all()
    dialog.run()
    answer = dialog.result
    for_all = every.get_active()
    dialog.destroy()
    if answer not in ("replace", "skip", "both"):
        return "cancel", False
    return answer, for_all


# --- everyday actions used by both programs ------------------------------------------------
def new_folder(parent, folder):
    """Make "New folder" (or "New folder (2)" ...) and return it, or None."""
    name = ask_text(parent, "New folder", "Name of the new folder", free_name(folder, "New folder"), ok="Create")
    if name is None:
        return None
    why = bad_name(name)
    if why:
        message(parent, "That name cannot be used.", why)
        return None
    made = folder.get_child(name)
    try:
        made.make_directory(None)
    except GLib.Error as err:
        message(parent, "The folder could not be made.", err.message)
        return None
    return made


def new_text(parent, folder):
    """Make an empty "New Text Document.txt" and return it, or None."""
    name = ask_text(parent, "New text document", "Name of the new document",
                    free_name(folder, "New Text Document.txt"), ok="Create", select_stem=True)
    if name is None:
        return None
    why = bad_name(name)
    if why:
        message(parent, "That name cannot be used.", why)
        return None
    made = folder.get_child(name)
    try:
        stream = made.create(Gio.FileCreateFlags.NONE, None)
        stream.close(None)
    except GLib.Error as err:
        message(parent, "The document could not be made.", err.message)
        return None
    return made


def rename(parent, gfile):
    """Ask for a new name and rename. Returns the renamed file, or None."""
    old = gfile.get_basename() or ""
    name = ask_text(parent, "Rename", "New name for \"%s\"" % old, old, ok="Rename", select_stem=True)
    if name is None or name == old:
        return None
    why = bad_name(name)
    if why:
        message(parent, "That name cannot be used.", why)
        return None
    folder = gfile.get_parent()
    if folder is not None and folder.get_child(name).query_exists(None):
        message(parent, "There is already something called \"%s\" here." % name, "Choose a different name.")
        return None
    try:
        return gfile.set_display_name(name, None)
    except GLib.Error as err:
        message(parent, "It could not be renamed.", err.message)
        return None


def delete(parent, files, done=None, for_good=False):
    """Move files to the Bin, or with for_good (Shift+Delete, or files already in
    the Bin) delete them permanently after asking."""
    files = list(files)
    if not files:
        return
    if for_good or any(is_trash(f) for f in files):
        what = "\"%s\"" % (files[0].get_basename() or "") if len(files) == 1 else "these %d items" % len(files)
        if not confirm(parent, "Permanently delete %s?" % what, "This cannot be undone.",
                       yes="Delete permanently", danger=True, icon="dialog-warning"):
            return
        Job(parent, "delete", files, done=done).start()
    else:
        Job(parent, "trash", files, done=done).start()


def empty_bin(parent, done=None):
    root = Gio.File.new_for_uri("trash:///")
    try:
        info = root.query_info("trash::item-count", Gio.FileQueryInfoFlags.NONE, None)
        count = info.get_attribute_uint32("trash::item-count")
    except GLib.Error:
        count = 0
    if not count:
        message(parent, "The Bin is already empty.", icon="user-trash")
        return
    if confirm(parent, "Permanently delete everything in the Bin?",
               "%s will be deleted. This cannot be undone." % plural(count, "item"),
               yes="Empty the Bin", danger=True, icon="user-trash-full"):
        Job(parent, "empty", done=done).start()


def bin_count():
    try:
        info = Gio.File.new_for_uri("trash:///").query_info("trash::item-count", Gio.FileQueryInfoFlags.NONE, None)
        return info.get_attribute_uint32("trash::item-count")
    except GLib.Error:
        return 0


def paste(parent, clipboard, folder, done=None):
    """Paste the files on the clipboard into `folder`."""
    files, cut = clipboard.read()
    if not files:
        return False
    Job(parent, "move" if cut else "copy", files, folder, done=done).start()
    if cut:
        clipboard.clear()
    return True


def drop_kind(context, widget, files, folder):
    """What dropping `files` on `folder` should do, decided the way Windows does:
    "move" within one drive, "copy" to another drive; Ctrl always copies and
    Shift always moves. None if there is nothing to do (dropped where they are)."""
    allowed = context.get_actions()
    mask = 0
    try:
        pointer = widget.get_display().get_default_seat().get_pointer()
        mask = widget.get_window().get_device_position(pointer)[3]
    except (AttributeError, TypeError):
        pass
    if mask & Gdk.ModifierType.CONTROL_MASK or not allowed & Gdk.DragAction.MOVE:
        return "copy"
    parent = files[0].get_parent()
    if parent is not None and parent.equal(folder):
        return None
    if mask & Gdk.ModifierType.SHIFT_MASK or is_trash(files[0]):
        return "move"
    try:
        here = folder.query_info("id::filesystem", Gio.FileQueryInfoFlags.NONE, None)
        there = files[0].query_info("id::filesystem", NOFOLLOW, None)
        if here.get_attribute_string("id::filesystem") == there.get_attribute_string("id::filesystem"):
            return "move"
    except GLib.Error:
        pass
    return "copy"


def tree_size(gfile, cancellable, report):
    """Work out the size of a folder on a thread; report(bytes, files, folders,
    finished) is called in the main loop now and then and at the end."""
    totals = [0, 0, 0]

    def walk(folder):
        try:
            children = folder.enumerate_children("standard::name,standard::type,standard::size", NOFOLLOW, cancellable)
        except GLib.Error:
            return
        while True:
            try:
                child = children.next_file(cancellable)
            except GLib.Error:
                break
            if child is None:
                break
            if child.get_file_type() == Gio.FileType.DIRECTORY:
                totals[2] += 1
                walk(folder.get_child(child.get_name()))
            else:
                totals[0] += child.get_size()
                totals[1] += 1
                if totals[1] % 500 == 0:
                    GLib.idle_add(report, totals[0], totals[1], totals[2], False)
        children.close(None)

    def run():
        walk(gfile)
        if not cancellable.is_cancelled():
            GLib.idle_add(report, totals[0], totals[1], totals[2], True)

    threading.Thread(target=run, daemon=True).start()


def properties(parent, gfile):
    """The Properties window of a file or folder."""
    try:
        info = gfile.query_info("standard::*,time::modified,trash::orig-path,access::can-write", NOFOLLOW, None)
    except GLib.Error as err:
        message(parent, "Its details could not be read.", err.message)
        return
    name = info.get_display_name()
    is_dir = info.get_file_type() == Gio.FileType.DIRECTORY
    dialog = Dialog(parent, "%s Properties" % name, None, None, [("Close", Gtk.ResponseType.CLOSE, "primary")], width=420)
    top = Gtk.Box(spacing=14)
    picture = Gtk.Image.new_from_pixbuf(load_icon(info.get_icon(), 48, "folder" if is_dir else "text-x-generic"))
    top.pack_start(picture, False, False, 0)
    title = label(name, "nk-head", wrap=True, selectable=True)
    title.set_max_width_chars(34)
    top.pack_start(title, True, True, 0)
    dialog.body.pack_start(top, False, False, 0)
    dialog.body.pack_start(Gtk.Separator(), False, False, 4)
    grid = Gtk.Grid(column_spacing=18, row_spacing=8)
    rows = []
    kind = "File folder" if is_dir else kind_text(info.get_content_type() or "", gfile.get_basename())
    rows.append(("Type", kind))
    where = info.get_attribute_byte_string("trash::orig-path")
    folder = gfile.get_parent()
    if where:
        rows.append(("Came from", os.path.dirname(where)))
    elif folder is not None:
        rows.append(("Location", folder.get_path() or folder.get_uri()))
    size_value = label("Working it out..." if is_dir else "%s (%s)" % (
        fmt_size(info.get_size()), "{:,} bytes".format(info.get_size())), selectable=True)
    rows.append(("Size", size_value))
    if is_dir:
        holds = label("", selectable=True)
        rows.append(("Contains", holds))
    rows.append(("Modified", fmt_date(info.get_attribute_uint64("time::modified"))))
    if not where and not info.get_attribute_boolean("access::can-write"):
        rows.append(("Access", "Read-only for you"))
    for row, (key, value) in enumerate(rows):
        grid.attach(label(key + ":", "nk-dim"), 0, row, 1, 1)
        widget = value if isinstance(value, Gtk.Widget) else label(value, wrap=True, selectable=True)
        if isinstance(widget, Gtk.Label):
            widget.set_max_width_chars(34)
            widget.set_line_wrap(True)
            widget.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        widget.set_hexpand(True)
        grid.attach(widget, 1, row, 1, 1)
    dialog.body.pack_start(grid, False, False, 0)
    stop = Gio.Cancellable()
    if is_dir and not is_trash(gfile):
        def report(total, files, folders, finished):
            if stop.is_cancelled():
                return False
            size_value.set_text("%s%s" % (fmt_size(total), "" if finished else " ..."))
            holds.set_text("%s, %s" % (plural(files, "file"), plural(folders, "folder")))
            return False
        tree_size(gfile, stop, report)
    elif is_dir:
        size_value.set_text("")
    dialog.ask()
    stop.cancel()
