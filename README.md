# Nekos OS

Nekos OS for ordinary PCs and laptops (64-bit Intel/AMD): a familiar
Windows 7-style Xfce desktop with original Neko fox artwork, Chromium with a
ChatGPT shortcut, everyday apps, a Task Manager, and plain `apt` for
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
- NVIDIA cards only have the basic open driver for now, which is too slow
  for most games.
- Some online games with anti-cheat refuse to run on Linux at all.

## Layout

```
VERSION                 Version number
REVISION                Name of the current revision (what "update" compares)
CHANGELOG.md            What changed
shared/                 The desktop itself
  install.sh            Turns a minimal Debian-family system into Nekos OS
  selftest.sh           Checks an installed system against this project
  packages.list         Apps and desktop components
  packages-remove.list  Other app stores / graphical updaters that are purged
  menu-hidden.list      Duplicate launchers hidden from the app menu
  artwork/              Wallpaper sources
  theme/                GTK theme recipe (colours, taskbar and menu styling)
  rootfs/               Files copied onto the system as-is (settings,
                        icons, launchers, the nekos-* tools)
platform/pc/            PC only
  packages.list         Firmware, drivers and tools real PCs need
  post-install.sh       PC steps run after shared/install.sh (boot menu)
  build-iso.ps1         Builds the installer image on Windows, in a builder VM
  build-iso.sh          The build itself (Debian live-build), run in that VM
  base.conf, preseed.cfg.in   The builder VM: pinned Debian ISO, unattended install
  test-vm.ps1           Tries the image in a throw-away VirtualBox VM
  live/                 What only the installer image has:
    package-lists/        live system, installer, boot loader packages carried on the image
    hooks/                build steps (apply Nekos, name the start menu entries)
    rootfs/               installer settings, look, steps and launcher
tools/                  Test update bundles, window-theme generator, VM test driver
screenshots/            Screenshots
docs/                   Installing, checking, updating
```

## Building the installer image

Needs Windows with VirtualBox 7.2 and Python 3, and about 30 GB free. From
PowerShell in this folder:

```powershell
.\platform\pc\build-iso.ps1 -Stage all
```

The first run creates a small Debian builder VM (it downloads the pinned
Debian ISO and checks its checksum), then builds the image inside it and
copies `NekosOS-<version>-<revision>-pc-amd64.iso`, its `.sha256` and its
package list to `dist\`. After a change only the build is needed:

```powershell
.\platform\pc\build-iso.ps1
```

Each build clears its working files afterwards and keeps only the two
newest images in `dist\` (the current one and the one before it); older ones
are deleted. `tools\prune-dist.ps1 -WhatIf` shows what that would remove.

`-Fast` uses lighter compression for a quick trial build. On Linux,
`sudo bash platform/pc/build-iso.sh` on a Debian 13 machine does the same
build without the VM.

To try the result in a VM:

```powershell
.\platform\pc\test-vm.ps1
```

Nothing in this project writes to a real drive. Putting the image on a USB
stick and installing is done by the person at the PC.

## What it is built from

Debian 13 "trixie" with its `non-free-firmware` section, Xfce, and the
Calamares installer with Debian's installer settings as the starting point.
Debian, Xfce, Chromium, LibreOffice and the other programs it carries
belong to their own projects and keep their own licences.
