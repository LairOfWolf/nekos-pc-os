#!/bin/bash
# Nekos OS shared installer.
#
# Turns a minimal Debian system into Nekos OS. The same script runs
#   - inside the installer image while it is built (--platform pc, Debian 13 amd64)
#   - on an installed PC via nekos-update          (--update)
# so the desktop layout, theme, artwork, terminal profile and launchers are
# defined once, here and in shared/rootfs.
#
# It is safe to run repeatedly. One-time system defaults (locale, time zone,
# keyboard, first-start wizard) are applied only on the first run so an update
# never undoes a choice the owner made later.
set -euo pipefail

PLATFORM=""
REVISION="dev"
UPDATE=0
while [ $# -gt 0 ]; do
    case $1 in
        --platform) PLATFORM=$2; shift 2 ;;
        --revision) REVISION=$2; shift 2 ;;
        --update) UPDATE=1; shift ;;
        -h|--help) sed -n '2,15p' "$0"; exit 0 ;;
        *) echo "Unknown option: $1" >&2; exit 2 ;;
    esac
done

case $PLATFORM in
    pc) ;;
    *) echo "Usage: install.sh --platform pc [--revision NAME] [--update]" >&2; exit 2 ;;
esac
[ "$(id -u)" -eq 0 ] || { echo "install.sh must run as root." >&2; exit 1; }

HERE=$(cd "$(dirname "$0")" && pwd)
SRC=$(dirname "$HERE")
VERSION=$(tr -d '[:space:]' < "$SRC/VERSION")
STATE=/var/lib/nekos
export DEBIAN_FRONTEND=noninteractive
export LC_ALL=C.UTF-8

log() { printf '\n==> %s\n' "$*"; }
read_list() { sed -e 's/#.*//' -e 's/[[:space:]]//g' -e '/^$/d' "$1"; }

mkdir -p "$STATE"

# A wrong clock makes every download below fail (signed files look "not valid
# yet"), so put it right first. Quietly does nothing where the clock is fine,
# where there is no network, and while an image is being built.
if [ -d /run/systemd/system ] && [ -f "$HERE/rootfs/usr/local/lib/nekos/clock-check" ]; then
    sh "$HERE/rootfs/usr/local/lib/nekos/clock-check" || true
fi

# --- 1. Packages -------------------------------------------------------------
log "Installing packages"
PKGS=()
while read -r pkg; do PKGS+=("$pkg"); done < <(read_list "$HERE/packages.list")
if [ -f "$SRC/platform/$PLATFORM/packages.list" ]; then
    while read -r pkg; do PKGS+=("$pkg"); done < <(read_list "$SRC/platform/$PLATFORM/packages.list")
fi
apt-get update
apt-get install -y --no-install-recommends "${PKGS[@]}"

# The web browser: Brave, from Brave's own package source (it is not in
# Debian). The key that proves its packages are genuine comes with Nekos OS;
# once Brave is installed its own package keeps that key up to date.
log "Installing the Brave web browser"
brave_key=/usr/share/keyrings/brave-browser-archive-keyring.gpg
brave_list=/etc/apt/sources.list.d/brave-browser-release.sources
[ -s "$brave_key" ] || install -D -m 644 "$HERE/keys/brave-browser-archive-keyring.gpg" "$brave_key"
cat > "$brave_list" <<EOF
Types: deb
URIs: https://brave-browser-apt-release.s3.brave.com
Suites: stable
Components: main
Architectures: amd64
Signed-By: $brave_key
EOF
brave_ok=0
if apt-get update -o Dir::Etc::sourcelist="$brave_list" -o Dir::Etc::sourceparts=- -o APT::Get::List-Cleanup=0 \
        && apt-get install -y --no-install-recommends brave-browser; then
    brave_ok=1
fi
if [ "$brave_ok" = 1 ]; then
    # Brave replaces the browser that earlier versions came with. What you had
    # in that browser (bookmarks, passwords) stays in your home folder, and
    # Brave offers to bring it across: Settings > Get started > Import.
    OLD_BROWSER=()
    for pkg in chromium chromium-sandbox chromium-common chromium-l10n; do
        if dpkg-query -W -f='${Status}' "$pkg" 2>/dev/null | grep -q 'ok installed'; then
            OLD_BROWSER+=("$pkg")
        fi
    done
    if [ ${#OLD_BROWSER[@]} -gt 0 ]; then
        log "Removing the earlier web browser (Brave takes its place)"
        apt-get purge -y "${OLD_BROWSER[@]}" || echo "Note: the earlier browser could not be removed now."
    fi
    rm -f /etc/chromium.d/nekos-password-store
    rmdir /etc/chromium.d 2>/dev/null || true
elif [ "$UPDATE" = 1 ] && command -v chromium >/dev/null 2>&1; then
    echo "Note: Brave could not be installed now (no network?). The browser you have stays; the next update tries again."
else
    echo "The Brave web browser could not be installed." >&2
    exit 1
fi

# Flatpak: add the Flathub source so "flatpak install flathub <app>" works.
# This adds no apps and no store window. Needs the network; skipped quietly
# without it and retried on the next run.
if command -v flatpak >/dev/null 2>&1; then
    flatpak remote-add --system --if-not-exists flathub https://dl.flathub.org/repo/flathub.flatpakrepo \
        || echo "Note: could not add the Flathub source now (no network?)."
fi

# The App Store (Bazaar): the one Flatpak app Nekos OS installs itself. Only on
# an installed, running PC: it is not put into the installer image, where it
# and the parts it needs would add about 1 GB. A PC that does not have it yet
# is offered it the first time App Store is opened (nekos-appstore).
APPSTORE=io.github.kolunmi.Bazaar
if [ -d /run/systemd/system ] && command -v flatpak >/dev/null 2>&1 \
        && ! flatpak info --system "$APPSTORE" >/dev/null 2>&1; then
    log "Installing the App Store (Bazaar, from Flathub; a large first download, about 1.6 GB on disk)"
    flatpak install --system -y --noninteractive flathub "$APPSTORE" \
        || echo "Note: the App Store could not be installed now (no network?). It is offered again when you open App Store."
fi

log "Removing other graphical app stores and package updaters"
PURGE=()
while read -r pkg; do
    if dpkg-query -W -f='${Status}' "$pkg" 2>/dev/null | grep -q 'ok installed'; then
        PURGE+=("$pkg")
    fi
done < <(read_list "$HERE/packages-remove.list")
if [ ${#PURGE[@]} -gt 0 ]; then
    apt-get purge -y "${PURGE[@]}"
fi

# --- 2. Files ----------------------------------------------------------------
log "Copying Nekos OS files"
stage=$(mktemp -d)
trap 'rm -rf "$stage"' EXIT
cp -r "$HERE/rootfs/." "$stage/"
chown -R root:root "$stage"
find "$stage" -type d -exec chmod 755 {} +
find "$stage" -type f -exec chmod 644 {} +
chmod 755 "$stage"/usr/local/bin/* "$stage"/usr/local/lib/nekos/*
# Normalise line endings in case the project was checked out with CRLF.
{ grep -rlI $'\r' "$stage" 2>/dev/null || true; } | xargs -r sed -i 's/\r$//'
# Files are put in place one by one. Folders that already exist are never
# touched (not their owner, not their mode, not even for a moment), which
# matters when this runs as an update on a system that is in use: copying
# with tar briefly locks / , /usr and /etc against every other program.
# Each file is replaced as a new file, so a script that is running keeps
# reading its old copy.
umask 022
( cd "$stage" && find . -type f -print0 ) | while IFS= read -r -d '' f; do
    f=${f#./}
    install -D -o root -g root -m "$(stat -c %a "$stage/$f")" "$stage/$f" "/$f"
done
if [ -n "$(find "$stage" -type l -print -quit)" ]; then
    echo "shared/rootfs contains symbolic links, which the installer does not copy." >&2
    exit 1
fi

# --- 3. Theme, wallpaper, icons ---------------------------------------------
log "Building the Nekos theme"
bash "$HERE/theme/build-theme.sh"

python3 "$HERE/theme/make-header.py" /etc/nekos/header.ansi

log "Preparing wallpapers"
mkdir -p /usr/share/backgrounds/nekos
rsvg-convert -w 1920 -h 1080 "$HERE/artwork/nekos-wallpaper.svg" -o /usr/share/backgrounds/nekos/nekos-fox.png
custom=""
for candidate in "$HERE"/artwork/wallpaper-source.png "$HERE"/artwork/wallpaper-source.jpg "$HERE"/artwork/wallpaper-source.jpeg; do
    [ -f "$candidate" ] && custom=$candidate && break
done
if [ -n "$custom" ]; then
    # The owner's chosen picture is the default wallpaper and sign-in background.
    python3 - "$custom" /usr/share/backgrounds/nekos/nekos-wallpaper.png <<'PY'
import sys
import gi
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf
GdkPixbuf.Pixbuf.new_from_file(sys.argv[1]).savev(sys.argv[2], "png", ["compression"], ["6"])
PY
else
    cp /usr/share/backgrounds/nekos/nekos-fox.png /usr/share/backgrounds/nekos/nekos-wallpaper.png
fi
if [ -d /usr/share/images/desktop-base ]; then
    update-alternatives --install /usr/share/images/desktop-base/desktop-background desktop-background \
        /usr/share/backgrounds/nekos/nekos-wallpaper.png 90 >/dev/null
fi

log "Tidying the app menu"
mkdir -p /usr/local/share/applications
while read -r id; do
    orig="/usr/share/applications/$id"
    over="/usr/local/share/applications/$id"
    if [ -f "$orig" ]; then
        # A full copy marked NoDisplay, so Exec and Icon keep working for anything that calls it.
        sed -e '/^NoDisplay=/d' -e '/^\[Desktop Entry\]/a NoDisplay=true' "$orig" > "$over"
    else
        rm -f "$over"
    fi
done < <(read_list "$HERE/menu-hidden.list")

# Brave keeps saved passwords in its own store. (Otherwise it asks for the
# "keyring" password at its first start on a PC that signs in automatically.)
# Its launcher is the one place to say so: it has no settings file for this.
if [ -f /usr/share/applications/brave-browser.desktop ]; then
    sed -e 's#^\(Exec=/usr/bin/brave-browser-stable\)#\1 --password-store=basic#' \
        /usr/share/applications/brave-browser.desktop > /usr/local/share/applications/brave-browser.desktop
else
    rm -f /usr/local/share/applications/brave-browser.desktop
fi

# New accounts start with the fox as their picture (sign-in screen and app menu).
# An account that still has the previous default picture gets the new one; a
# picture someone chose themselves is left alone.
old_face=""
[ -f /etc/skel/.face ] && old_face=$(sha256sum /etc/skel/.face | cut -d' ' -f1)
rsvg-convert -w 256 -h 256 /usr/share/icons/hicolor/scalable/apps/nekos-fox.svg -o /etc/skel/.face
if [ -n "$old_face" ] && [ "$old_face" != "$(sha256sum /etc/skel/.face | cut -d' ' -f1)" ]; then
    for face in /home/*/.face; do
        [ -f "$face" ] && [ ! -L "$face" ] || continue
        if [ "$(sha256sum "$face" | cut -d' ' -f1)" = "$old_face" ]; then
            install -m 644 -o "$(stat -c %u "$face")" -g "$(stat -c %g "$face")" /etc/skel/.face "$face"
        fi
    done
fi

gtk-update-icon-cache -q -f -t /usr/share/icons/hicolor || true
gtk-update-icon-cache -q -f -t /usr/share/icons/Nekos || true
# The paw pointer everywhere, also where the desktop's own setting is not
# read (the sign-in screen, programs started as root).
update-alternatives --install /usr/share/icons/default/index.theme x-cursor-theme \
    /usr/share/icons/Nekos/cursor.theme 95 >/dev/null
update-desktop-database -q /usr/share/applications /usr/local/share/applications 2>/dev/null || true

# --- 4. Shell hook -----------------------------------------------------------
# /etc/bash.bashrc is read by every interactive Bash, for users and root alike.
# (the pattern is written P[i] so renaming tools leave it alone)
sed -i -e 's/^# >>> Nekos P[i] OS >>>/# >>> Nekos OS >>>/' -e 's/^# <<< Nekos P[i] OS <<<$/# <<< Nekos OS <<</' /etc/bash.bashrc
if ! grep -q '/etc/nekos/bashrc' /etc/bash.bashrc; then
    log "Adding the Nekos prompt hook to /etc/bash.bashrc"
    cat >> /etc/bash.bashrc <<'EOF'

# >>> Nekos OS >>> prompt, welcome header and completion for interactive shells
[ -r /etc/nekos/bashrc ] && . /etc/nekos/bashrc
# <<< Nekos OS <<<
EOF
fi

# --- 5. One-time system defaults --------------------------------------------
if [ ! -e "$STATE/system-defaults-applied" ]; then
    log "Applying system defaults: English (Australia), Australia/Brisbane, US keyboard"
    sed -i -e 's/^# *\(en_AU\.UTF-8 UTF-8\)/\1/' -e 's/^# *\(en_US\.UTF-8 UTF-8\)/\1/' /etc/locale.gen
    grep -q '^en_AU.UTF-8 UTF-8' /etc/locale.gen || echo 'en_AU.UTF-8 UTF-8' >> /etc/locale.gen
    locale-gen
    update-locale LANG=en_AU.UTF-8 LANGUAGE=en_AU:en

    ln -sf /usr/share/zoneinfo/Australia/Brisbane /etc/localtime
    echo Australia/Brisbane > /etc/timezone

    cat > /etc/default/keyboard <<'EOF'
# Keyboard layout for the console, the sign-in screen and new accounts.
# Chosen in the first-start wizard; change with: sudo dpkg-reconfigure keyboard-configuration
XKBMODEL="pc105"
XKBLAYOUT="us"
XKBVARIANT=""
XKBOPTIONS=""
BACKSPACE="guess"
EOF
    echo a4 > /etc/papersize

    # Arm the first-start wizard unless a regular account already exists.
    if ! awk -F: '$3 >= 1000 && $3 < 60000 { found = 1 } END { exit !found }' /etc/passwd; then
        : > "$STATE/firstboot-pending"
    fi
    : > "$STATE/system-defaults-applied"
fi

# --- 6. Services -------------------------------------------------------------
log "Enabling services"
systemctl enable NetworkManager.service lightdm.service nekos-firstboot.service
systemctl enable bluetooth.service 2>/dev/null || true
systemctl enable systemd-timesyncd.service 2>/dev/null || true
systemctl enable nekos-gpu-fallback.service 2>/dev/null || true
systemctl set-default graphical.target
# On a running system (an update): load new or changed service files and
# permission rules now. Inside an image build these are ignored.
if [ -d /run/systemd/system ]; then
    systemctl daemon-reload || true
    systemctl try-reload-or-restart polkit.service || true
    # Start keeping the clock right straight away (new in 0.4.4).
    timedatectl set-ntp true 2>/dev/null || true
    # Drive rules (the installer media stays off the desktop).
    udevadm control --reload || true
    udevadm trigger --subsystem-match=block --action=change || true
fi

# --- 7. Release information --------------------------------------------------
cat > /etc/nekos-release <<EOF
NEKOS_NAME="Nekos OS"
NEKOS_VERSION="$VERSION"
NEKOS_REVISION="$REVISION"
NEKOS_PLATFORM="$PLATFORM"
NEKOS_BUILD_DATE="$(date -u +%Y-%m-%d)"
EOF
# The text sign-in screen (seen only when the desktop did not start) says how
# to get help.
printf 'Nekos OS %s \\n \\l\n\nIf the desktop did not start: log in here, then type  nekos-rescue\n\n' "$VERSION" > /etc/issue

# --- 8. Platform-specific steps ---------------------------------------------
if [ -f "$SRC/platform/$PLATFORM/post-install.sh" ]; then
    log "Running $PLATFORM platform steps"
    NEKOS_UPDATE=$UPDATE bash "$SRC/platform/$PLATFORM/post-install.sh"
fi

log "Nekos OS $VERSION ($REVISION, $PLATFORM) is installed"
