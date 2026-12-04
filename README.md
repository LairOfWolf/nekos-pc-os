# Nekos OS

Nekos OS for ordinary PCs and laptops (64-bit Intel/AMD): a familiar
Windows 7-style Xfce desktop with original Neko fox artwork, Chromium with
ChatGPT and Claude shortcuts, everyday apps, a Task Manager, and plain `apt` for
installing and updating, on a Debian 13 base with the firmware and drivers
PCs need.

**This is the PC version.** Nekos started on the Raspberry Pi, as Nekos Pi
OS, and Nekos OS has the same theme and look. It is a separate system all the
same: built for PC hardware, with its own installer, drivers and updates, so
a few things work a little differently. It does not run on a Raspberry Pi,
and nothing here is needed for one.

It comes as one file, an `.iso` image. Written to a USB stick, it starts a
PC into the Nekos desktop without changing anything, and can install Nekos OS
to the PC's own drive from there.

## Download

**[Get the latest installer image](https://github.com/LairOfWolf/nekos-pc-os/releases/latest)**:
on that page, under Assets, take the file ending in `-pc-amd64.iso`
(about 1.5 GB). The `.sha256` file next to it is for checking the download.

## Start here

- **Install it on a PC:** [docs/PC-INSTALL.md](docs/PC-INSTALL.md)
- **What to check on a PC:** [docs/CHECKLIST.md](docs/CHECKLIST.md)
- **How updates work, and how to publish one:** [docs/UPDATES.md](docs/UPDATES.md)
- **What changed:** [CHANGELOG.md](CHANGELOG.md)
- **What it looks like:** `screenshots/`

## What you get

- Starts on UEFI PCs, with Secure Boot on or off, and on older BIOS PCs.
- A live session to try it first; an installer that can take the whole
  disk, sit alongside Windows, or use partitions you choose, with optional
  encryption. No network is needed to install.
- Debian's firmware for common graphics, sound, Wi-Fi and Bluetooth
  hardware, and processor microcode updates.
- `update` in the terminal (or Nekos Settings > Updates) updates
  everything in one go: Debian packages, Flatpak apps and the Nekos layer.
  The Nekos layer comes from this repository; no account or token is needed.
- **Task Manager** (Ctrl+Shift+Esc): running apps and processes, live
  performance graphs and startup apps, in the Nekos look.
- **Neko PC**: your folders and every drive, with a bar of how full each
  one is, like "This PC" on Windows.
- **Windows+Shift+S** copies a picture of part of the screen, ready to
  paste.
- **App Store** (Bazaar) to find and install apps with a few clicks, from
  Flathub. That includes Steam and other game launchers; see "Games" below.
- `apt` in the terminal works as on any Debian system: `apt search`,
  `sudo apt install`, `sudo apt remove`.
- Apps from outside apt are supported (`.deb`, AppImage, Flatpak with
  Flathub) but none are pre-installed.

## Games

Games that support Linux run, and so do many Windows games through Steam
(install Steam, Heroic or Lutris from the App Store). What to expect:

- Install Nekos OS on the PC itself. In a virtual machine there is no real
  graphics card, so games run badly or not at all.
- Intel and AMD graphics work as shipped.
- NVIDIA cards start on the basic open driver, which is too slow for most
  games. Install NVIDIA's own driver from **Nekos Settings > Graphics**
  (or `sudo nekos-nvidia install`). It walks through the one-time Secure
  Boot approval, and the desktop keeps working if that step is missed.
- Some online games with anti-cheat refuse to run on Linux at all.

## The Raspberry Pi version

Nekos Pi OS, the Raspberry Pi version, exists and works, but it is private
for now. It is still a work in progress, and for the moment most of the
effort is going into this PC version first. The plan is to release the
Raspberry Pi version for everyone later on, probably in about three to four
months.

## What it is built from

Debian 13 "trixie" with its `non-free-firmware` section, Xfce, and the
Calamares installer with Debian's installer settings as the starting point.
Debian, Xfce, Chromium, LibreOffice and the other programs it carries
belong to their own projects and keep their own licences.

## Copyright

Nekos OS is copyright (c) 2026 NekoDev. All rights reserved.

You are welcome to download it from this repository, install it and use it
for free. Please do not redistribute it, publish changed versions of it, sell
it, or reuse the Nekos name, fox logo or artwork without permission. The full
terms are in [LICENSE](LICENSE). The programs Nekos OS is built from (Debian
and the rest) belong to their own authors and keep their own licences.
