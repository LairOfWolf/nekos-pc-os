# Nekos OS changelog

Changes reach an installed PC with `update` (see `docs/UPDATES.md`). A new
installer image is built when new installs should start from a newer state.

Revisions are named by stage: `alpha-1`, `alpha-2`, ... then beta, then
release.

## 0.4.1 - bin, paw and taskbar (revision `alpha-2`)

Arrives as an update. Sign out and back in afterwards to see the new icon
and pointer.

- **The installer stick no longer shows on the desktop.** Left plugged in
  after installing, the installer's USB stick or disc used to appear as a
  drive ("Nekos OS 0.4.0", with a disc icon). It is now ignored by the
  desktop and file manager. Nothing on the stick is changed and it still
  starts a PC. If it was already showing when the update ran, it goes after
  the next restart or once the stick is pulled out.
- **New rubbish bin icon**, on the desktop and in the file manager.
- **Paw mouse pointer.** The click point is the centre of the paw: what is
  under the middle of it is what gets clicked. Text, resize, hand and busy
  pointers are unchanged.
- **Nekos Settings can hide the taskbar**: "Hide the taskbar automatically"
  slides it away until the mouse touches the bottom of the screen.
- The bin and the pointer live in a small "Nekos" icon theme on top of the
  stock one. If you had picked another icon or pointer theme yourself in
  Appearance or Mouse settings, yours is kept.

## 0.4.0 - Nekos OS (revision `alpha-1`)

Arrives as an update on a PC running 0.3.0, and as a new installer image.

- **The name is Nekos OS** everywhere: boot menu, sign-in, terminal banner,
  app menu, the installer and its desktop icon, the documentation and the
  image's file name (`NekosOS-<version>-<revision>-pc-amd64.iso`).
  **Nekos Settings** is the new name of the settings program.
- **New fox logo** for the menu button, Nekos Settings, the installer, the
  start menu of the USB stick, the fox wallpaper and the default account
  picture. An account that still had the old default picture gets the new
  one; a picture you chose yourself is left alone.
- **Revisions are called alpha** from here on.
- This is a PC system only: what was there for other hardware is gone
  (power and heat flags in Task Manager that PCs never report, and a few
  package and wording leftovers).

After this update, sign out and back in to see the new name and logo.

## 0.3.0 - first installer image

The first image for ordinary PCs: one `.iso` file that starts a PC from a
USB stick into the desktop and can install it to the PC's drive. It was
published under the project's earlier name.

- **Live session.** Starts on UEFI PCs (Secure Boot on or off) and on older
  BIOS PCs, signs in by itself, and changes nothing on the PC until the
  installer is run.
- **Installer** (Calamares, in the Nekos colours): language, location,
  keyboard, where to install (erase the disk, install alongside Windows,
  replace a partition, or manual; optional encryption), your account, a
  summary and a last confirmation. No network is needed: the boot loader
  packages for each kind of PC are carried on the image.
- **PC hardware support**: Debian's firmware for Intel, AMD and NVIDIA
  graphics, sound, Wi-Fi and Bluetooth chipsets; Intel and AMD microcode;
  Mesa 3D and video-decoding drivers; Wi-Fi tools; and other systems on the
  same PC (Windows, for example) listed in the start menu.
- **Updates from a public repository**, `LairOfWolf/nekos-pc-os`: `update`
  and Settings > Updates work with no account and no token.
- The folder on the EFI partition is named `debian`, which Debian's Secure
  Boot-signed boot loader requires; the boot menu shows the system's name.
- Built with Debian's live-build in a builder VM
  (`platform/pc/build-iso.ps1`); tried in a VM with
  `platform/pc/test-vm.ps1`.

## What the desktop had from the start

- **Desktop**: a Windows 7-style Xfce layout with a bottom taskbar, a
  searchable app menu, window snapping, and the Nekos theme for windows,
  menus and the sign-in screen.
- **Task Manager** (Ctrl+Shift+Esc): open apps and their processes with live
  CPU and memory use, sorting, search and End task; live performance graphs
  for CPU, memory, disk, network and temperature; and startup apps with a
  switch for each.
- **`update`**: one command (and a section in Settings) for Debian packages,
  Flatpak apps and the Nekos layer. Nothing checks in the background.
- **Terminal**: night-sky colours, a two-line prompt showing user, folder,
  Git branch and exit code, and a welcome banner (`nekos-header off` hides
  it).
- **Apps from outside apt** are supported, none pre-installed:
  double-clicking a `.deb` installs it with apt in a terminal, an
  `.AppImage` runs after asking once, and Flatpak is set up with Flathub.
- **Everyday apps**: Chromium with a ChatGPT shortcut, LibreOffice Writer
  and Calc, VLC, a PDF viewer, an image viewer and a text editor.
- **No graphical app store or updater**: maintenance is plain `apt`.
