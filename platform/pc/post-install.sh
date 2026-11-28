#!/bin/bash
# PC version steps that do not apply to the Raspberry Pi.
# Called by shared/install.sh after the shared layer is in place: once while
# the installer image is built (inside the image, no boot loader yet) and
# again on an installed PC whenever "nekos-update" runs.
set -euo pipefail

# Let NetworkManager (and its tray icon) manage the network card. A Debian
# base may have configured it in /etc/network/interfaces, which hides it from
# NetworkManager; keep only the loopback entry.
if grep -Eq '^(allow-hotplug|auto|iface) +(en|eth|wl)' /etc/network/interfaces 2>/dev/null; then
    cat > /etc/network/interfaces <<'EOF'
# Network interfaces are managed by NetworkManager (see the taskbar network icon).
source /etc/network/interfaces.d/*

auto lo
iface lo inet loopback
EOF
fi

# Boot menu: Nekos name, a short wait, and list other systems found on the
# PC (Windows, for example) so they can still be started. A drop-in keeps
# /etc/default/grub, which the installer writes for this PC, untouched.
mkdir -p /etc/default/grub.d
#
# The name is set for the menu only (grub-mkconfig, which sets
# grub_mkconfig_dir before reading this file). grub-install reads the same
# file to name the folder on the EFI partition, and that folder has to stay
# "debian": Debian's Secure Boot-signed GRUB looks for its settings in
# EFI/debian and nowhere else.
cat > /etc/default/grub.d/nekos.cfg <<'EOF'
if [ -n "${grub_mkconfig_dir:-}" ]; then
    GRUB_DISTRIBUTOR="Nekos Pi OS"
fi
GRUB_TIMEOUT=3
GRUB_DISABLE_OS_PROBER=false
EOF
# Only on an installed, running PC. While the image is built there is no boot
# loader to configure; the installer does that on the target PC.
if [ -d /run/systemd/system ] && [ -d /boot/grub ] && command -v update-grub >/dev/null 2>&1; then
    update-grub
fi

# Left over from the VirtualBox preview this version started from.
rm -f /etc/X11/xorg.conf.d/20-nekos-preview-display.conf
