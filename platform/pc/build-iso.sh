#!/bin/bash
# Build the Nekos OS PC installer image (x86-64) with Debian's live-build.
#
# Run as root on a Debian 13 x86-64 machine or VM with about 25 GB free in
# the work folder (platform/pc/build-iso.ps1 does this in a builder VM). It
# never touches a real drive: the result is an .iso file.
#
#   build-iso.sh [--work DIR] [--fast]
#
#   --work DIR   where the image is built (default /work)
#   --fast       lighter compression: quicker to build, larger file. For
#                trying a change, not for handing out.
#
# What it does:
#   1. builds a minimal Debian 13 system with the packages from
#      shared/packages.list and platform/pc/packages.list
#   2. runs shared/install.sh inside it (the Nekos desktop), then sets
#      up the installer (platform/pc/live/)
#   3. packs it as a bootable image that starts on UEFI (Secure Boot
#      included) and older BIOS PCs, with the boot loader packages the
#      installer needs carried on the image itself
#   4. leaves NekosOS-<version>-<revision>-pc-amd64.iso, its .sha256 and
#      the package list in DIR/out
set -euo pipefail

WORK=/work
FAST=0
while [ $# -gt 0 ]; do
    case $1 in
        --work) WORK=$2; shift 2 ;;
        --fast) FAST=1; shift ;;
        -h|--help) sed -n '2,23p' "$0"; exit 0 ;;
        *) echo "Unknown option: $1" >&2; exit 2 ;;
    esac
done
[ "$(id -u)" -eq 0 ] || { echo "build-iso.sh must run as root." >&2; exit 1; }

HERE=$(cd "$(dirname "$0")" && pwd)
SRC=$(cd "$HERE/../.." && pwd)
VERSION=$(tr -d '[:space:]' < "$SRC/VERSION")
REVISION=$(tr -d '[:space:]' < "$SRC/REVISION")
DEBIAN_RELEASE=trixie
LB_NAME="NekosOS-$VERSION-$REVISION-pc"      # live-build adds "-amd64"
NAME="$LB_NAME-amd64"

log() { printf '\n==> %s\n' "$*"; }
read_list() { sed -e 's/#.*//' -e 's/[[:space:]]//g' -e '/^$/d' "$1"; }

log "Installing the build tools"
export DEBIAN_FRONTEND=noninteractive
apt-get update -qq
apt-get install -y -qq live-build apt-utils xz-utils >/dev/null

LIVE="$WORK/live"
mkdir -p "$LIVE"
cd "$LIVE"
if [ -d .build ] || [ -d chroot ] || [ -d binary ]; then
    log "Clearing the previous build (downloaded packages are kept)"
    lb clean >/dev/null
fi
rm -rf config auto local

if [ "$FAST" = 1 ]; then COMPRESSION=zstd; else COMPRESSION=xz; fi
LIVE_BOOT="boot=live components username=nekos user-fullname=Nekos hostname=nekos locales=en_AU.UTF-8 keyboard-layouts=us timezone=Australia/Brisbane"

log "Configuring live-build ($DEBIAN_RELEASE, $COMPRESSION compression)"
lb config \
    --distribution "$DEBIAN_RELEASE" \
    --archive-areas "main non-free-firmware" \
    --apt-recommends false \
    --bootloaders "grub-pc,grub-efi" \
    --uefi-secure-boot enable \
    --debian-installer none \
    --firmware-chroot false \
    --firmware-binary false \
    --memtest none \
    --security true \
    --updates true \
    --backports false \
    --bootappend-live "$LIVE_BOOT quiet" \
    --bootappend-live-failsafe "$LIVE_BOOT nomodeset" \
    --chroot-squashfs-compression-type "$COMPRESSION" \
    --iso-application "Nekos OS" \
    --iso-publisher "Nekos OS" \
    --iso-preparer "live-build" \
    --iso-volume "Nekos OS $VERSION" \
    --image-name "$LB_NAME" \
    >/dev/null

# --- Packages ---------------------------------------------------------------
# The Nekos package set goes in as a live-build list so downloads are cached
# between builds; shared/install.sh then finds everything already installed.
{
    read_list "$SRC/shared/packages.list"
    read_list "$HERE/packages.list"
} > config/package-lists/nekos.list.chroot
for list in "$HERE"/live/package-lists/*; do
    read_list "$list" > "config/package-lists/$(basename "$list")"
done

# --- This project, for the hook that runs inside the image ---------------------
# Used from a copy with Unix line endings, so a Windows checkout builds the
# same image.
TREE=config/includes.chroot_after_packages/opt/nekos-src
mkdir -p "$TREE"
cp -r "$SRC/VERSION" "$SRC/REVISION" "$SRC/CHANGELOG.md" "$SRC/shared" "$SRC/platform" "$TREE/"
{ grep -rlI $'\r' "$TREE" 2>/dev/null || true; } | xargs -r sed -i 's/\r$//'

for hook in "$HERE"/live/hooks/*.hook.*; do
    sed 's/\r$//' "$hook" > "config/hooks/normal/$(basename "$hook")"
    chmod 755 "config/hooks/normal/$(basename "$hook")"
done

# --- Start menu of the USB stick ----------------------------------------------
# live-build's own GRUB menu, with the Nekos fox and name as the background.
mkdir -p config/bootloaders
cp -r /usr/share/live/build/bootloaders/grub-pc config/bootloaders/
sed -i 's/^title-text:.*/title-text: ""/' config/bootloaders/grub-pc/live-theme/theme.txt
# Start the first entry by itself after ten seconds, as people expect.
sed -i 's/^set default=0$/set default=0\nset timeout=10/' config/bootloaders/grub-pc/config.cfg
grep -q '^set timeout=10$' config/bootloaders/grub-pc/config.cfg || { echo "Could not set the start menu timeout" >&2; exit 1; }
{
    cat <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="800" height="600" viewBox="0 0 800 600">
  <defs>
    <linearGradient id="nekos-bg" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#40638f"/>
      <stop offset="1" stop-color="#16263a"/>
    </linearGradient>
  </defs>
  <rect width="800" height="600" fill="url(#nekos-bg)"/>
  <g transform="translate(330,50) scale(1.09375)">
EOF
    sed -n '/<svg/,$p' "$SRC/shared/rootfs/usr/share/icons/hicolor/scalable/apps/nekos-fox.svg" | sed 's/\r$//'
    cat <<EOF
  </g>
  <text x="400" y="240" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-size="34" font-weight="bold" fill="#ffffff">Nekos OS</text>
  <text x="400" y="272" text-anchor="middle" font-family="DejaVu Sans, sans-serif" font-size="16" fill="#dbe7ff">$VERSION ($REVISION)</text>
</svg>
EOF
} > config/bootloaders/splash.svg

# --- Build ------------------------------------------------------------------
log "Building $NAME (this takes a while)"
lb build

ISO="$LIVE/$NAME.hybrid.iso"
[ -f "$ISO" ] || { echo "Expected image not found: $ISO" >&2; ls -l "$LIVE" >&2; exit 1; }

# --- Checks -----------------------------------------------------------------
log "Checking the image"
for deb in grub-efi-amd64_ grub-efi-amd64-signed_ shim-signed_ grub-efi-ia32_ grub-pc_; do
    find binary/pool -name "${deb}*.deb" | grep -q . || { echo "Missing from the image's package pool: $deb" >&2; exit 1; }
done
[ -f binary/live/filesystem.squashfs ] || { echo "No system image on the disc" >&2; exit 1; }
[ -f binary/boot/grub/splash.png ] || echo "Note: the start menu has no background picture."

# The installer adds the boot loader with the disc as its only package
# source. Prove now, against the finished system, that each set resolves from
# the disc alone (apt's simulate mode installs nothing).
mkdir -p chroot/run/live/medium chroot/tmp/nekos-check/lists/partial
mount --bind binary chroot/run/live/medium
trap 'umount chroot/run/live/medium 2>/dev/null || true' EXIT
echo "deb [trusted=yes] file:/run/live/medium $DEBIAN_RELEASE main" > chroot/tmp/nekos-check/media.list
APT_MEDIA="-o Dir::Etc::sourcelist=/tmp/nekos-check/media.list -o Dir::Etc::sourceparts=- -o Dir::State::lists=/tmp/nekos-check/lists -o Debug::NoLocking=true"
# shellcheck disable=SC2086
chroot chroot apt-get $APT_MEDIA -qq update
for set in "grub-efi-amd64 grub-efi-amd64-signed shim-signed" "grub-efi-ia32" "grub-pc"; do
    # shellcheck disable=SC2086
    if chroot chroot apt-get $APT_MEDIA -s -y --no-install-recommends install $set >/tmp/nekos-apt-check.log 2>&1; then
        echo "  boot loader set resolves from the disc: $set"
    else
        cat /tmp/nekos-apt-check.log >&2
        echo "The installer could not install '$set' from the disc alone." >&2
        exit 1
    fi
done
umount chroot/run/live/medium
trap - EXIT
rm -rf chroot/tmp/nekos-check

# --- Deliverables -----------------------------------------------------------
OUT="$WORK/out"
mkdir -p "$OUT"
rm -f "$OUT/$NAME.iso" "$OUT/$NAME.iso.sha256" "$OUT/$NAME.packages"
mv "$ISO" "$OUT/$NAME.iso"
cp "$LIVE/$NAME.packages" "$OUT/$NAME.packages"
( cd "$OUT" && sha256sum "$NAME.iso" > "$NAME.iso.sha256" )

# --- Tidy up -----------------------------------------------------------------
# The build tree (several GB) is not needed once the image exists; downloaded
# packages stay cached for the next build. Only this build's files stay in
# the output folder.
log "Clearing the build tree"
( cd "$LIVE" && lb clean >/dev/null 2>&1 ) || true
find "$OUT" -maxdepth 1 -type f ! -name "$NAME.*" -delete
apt-get clean

log "Done"
ls -lh "$OUT"
cat "$OUT/$NAME.iso.sha256"
