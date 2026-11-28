# Nekos Pi OS changelog (PC version)

The PC version began as a copy of the Raspberry Pi version at 0.3.0
(revision `preview-2.3`). Entries from "0.3.0 - Task Manager" down are that
shared history: the "previews" they mention were VirtualBox test builds made
before the Pi image, and the Pi notes do not apply to PCs.

Changes reach an installed PC with `update` (see `docs/UPDATES.md`). A new
installer image is built when new installs should start from a newer state.

## PC version 1 - installer image (0.3.0, revision `preview-2.3`)

The first Nekos Pi OS for ordinary PCs: one `.iso` file that starts a PC
from a USB stick into the Nekos desktop and can install it to the PC's drive.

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
- **No first-start wizard on a PC.** The installer makes the administrator
  account, with the same groups the wizard gives on the Pi.
- **Updates from a public repository**, `LairOfWolf/nekos-pc-os`: `update`
  and Nekos Pi Settings > Updates work with no account and no token. The
  "Connect to GitHub" step is hidden on the PC version.
- The boot menu says "Nekos Pi OS"; the folder on the EFI partition stays
  `debian`, which Debian's Secure Boot-signed boot loader requires.
- Built with Debian's live-build in a builder VM
  (`platform/pc/build-iso.ps1`). The earlier VirtualBox appliance (`.ova`)
  build is gone from this version: the image itself starts in a VM
  (`platform/pc/test-vm.ps1`).

## 0.3.0 - Task Manager (revision `preview-2.3`)

Arrives as an update (`update`, or Nekos Pi Settings > Updates) on a device
running 0.2.2. No fresh VM or re-written card needed.

- **New: Task Manager**, an original Nekos Pi OS program in the night-sky
  colours. Open it with **Ctrl+Shift+Esc** or from the app menu.
  - *Processes*: open apps (each expands to show its processes), background
    processes and system processes, with live CPU and memory use, warm
    tinting for busy rows, sorting by any column, search, **End task**, and a
    right-click menu (End task, Force end task, Open file location). Ending a
    system process asks first.
  - *Performance*: live 60-second graphs for CPU (with a meter per core),
    memory, disk and network, and processor temperature where the hardware
    reports it (the Raspberry Pi does), with the Pi's power and heat warnings.
  - *Startup apps*: what starts at sign-in, with a switch for each entry.
- The Xfce task manager stays installed (`xfce4-taskmanager`) but is no
  longer in the menu, so there is one Task Manager.
- Adds three small support packages: `python3-psutil`, `python3-gi-cairo`,
  `gir1.2-wnck-3.0`.

## 0.2.2 - updates in Settings (revision `preview-2.2`), Pi test build 2

Requested after the first Pi test: three ways to update a device.

- **Nekos Pi Settings has an Updates section.** *Check for updates* shows
  what is available for the system, Flatpak apps and Nekos Pi OS, without a
  password and without changing anything. *Install updates* opens a window
  that runs `update` and asks for your password. *Install from USB or
  file...* installs a `nekos-update.tar.gz` offline. *Connect...* stores the
  device's read-only GitHub token.
- Checking happens only when the button is pressed. There is still no
  background updater, tray icon or app store.
- `update` refuses to call a network failure "up to date", keeps existing
  settings files when run without questions, and names the Settings route.
- **Installer fix.** Applying an update to a running system briefly made
  `/`, `/usr` and `/etc` unreadable to other programs (a side effect of how
  files were copied, present since Preview 1). Files are now put in place
  one by one and existing folders are never touched.
- **Pi test build 2** includes all of the above, so a freshly written card
  has the three update routes from the first start.

File: `dist/NekosPiOS-0.2.2-preview-2.2-arm64.img.xz`
SHA-256: `ca0ce8f4cc77271539cf7a4d03738fab2d53045a702b8c41b0076a01187922bb`

## 0.2.1 - update (revision `preview-2.1`)

Arrives through `sudo nekos-update` on the Preview 2 VM and on a Pi written
from Pi test build 1. No fresh VM or re-written card needed, and no layout
change.

- **New `update` command.** Typing `update` (or `sudo update`) in the
  terminal updates everything in one go: the system and its apps with apt
  (on the Pi that includes the kernel and firmware), Flatpak apps if any are
  installed, then the Nekos Pi OS layer from GitHub. `update --check` only
  shows what is available. It says when a restart is needed. On a device
  with no GitHub token yet, the Nekos part is skipped with a one-line
  reminder and the rest still runs.
- `nekos-help` lists it first.

## 0.2.0 - Pi test build 1 (from Preview 2)

The first Raspberry Pi image, built at the owner's request so Preview 2 can
be tried on the real Raspberry Pi 4. Same desktop, theme, terminal and apps
as Preview 2; nothing in `shared/` changed.

- Base: Raspberry Pi OS 64-bit (Debian 13 "trixie") built with the official
  pi-gen `arm64` branch at commit `c0d2c9f` (2026-11-06). Standard Raspberry
  Pi kernel 6.18.60, firmware, drivers and apt sources.
- Pi-only additions: Raspberry Pi's Chromium build and its default settings,
  the Pi's Xorg graphics checks, and start-up ordering so the first-start
  setup waits for them.
- The image has no account: the first-start setup creates it, as on the PC.
  SSH is off. Wireless country is preset to Australia. Host name `nekos-pi`.
- Checked in the image and in an ARM64 emulator; **not yet started on a
  physical Pi**. See `docs/PI-TEST-1-NOTES.md`.

File: `dist/NekosPiOS-0.2.0-preview-2-arm64.img.xz`
SHA-256: `d3f7cfabaffcfdc6ac0238e168b4f520b81e05a153c342026f9f04e219ba2148`

## 0.2.0 - Preview 2

Changes requested after Preview 1. Needs a fresh VM to see the new
first-start and sign-in screens; everything else also arrives through
`sudo nekos-update`. Layout unchanged: no `nekos-desktop-reset` needed.

- **Terminal redesigned.** Night-sky colours from the wallpaper (deep navy,
  crimson, cyan, violet, amber), slightly see-through window, no menu bar
  (right-click > Show Menubar), auto-hiding scrollbar. Two-line prompt made of
  coloured blocks: user@host, folder, Git branch, and the exit code after a
  failed command; root gets a crimson block and a red `#`. New gradient
  "NEKOS PI OS" banner with version, kernel, uptime and memory.
  `nekos-header off` still hides the banner; `NEKOS_PROMPT=plain` in
  `~/.bashrc` gives the classic one-line prompt.
- **First-start setup redesigned** as a dark glass panel in the wallpaper's
  colours, with a branding strip and the three steps listed.
- **Sign-in screen restyled** to match the setup screen.
- **"Nekos Pi OS Settings" is now "Nekos Pi Settings"** in the menu and its
  window title.
- **Apps from outside apt are supported; none are added.** Double-clicking a
  `.deb` installs it with apt in a terminal. Double-clicking an `.AppImage`
  runs it (after asking once). Flatpak is set up with the Flathub source:
  `flatpak install flathub <app>`. Qt/KDE apps follow the Nekos theme, apps
  that need a system password store find one, and file-type defaults are set.
  There is still no graphical app store or updater.
- **Updates from GitHub.** `sudo nekos-update` now fetches from the project's
  GitHub repository; `--check` only looks, `--set-token`
  stores the device's read-only token, `--local` keeps the old
  try-before-approval path from the Windows PC.

File: `dist/NekosPiOS-preview-2.ova`
SHA-256: `5bf53d170de3b48b512426f186425e1d396f8ecd491d9459a838bd6c42a244dd`

## 0.1.0 - Preview 1

First preview of the PC build (Debian 13 x86-64, Xfce 4.20, VirtualBox OVA).

- Bottom slate-blue taskbar with a searchable app menu, pinned Chromium,
  ChatGPT, Files and Terminal, window buttons, system tray (network, Bluetooth,
  volume), clock and Show Desktop.
- Nekos window theme: glossy slate-blue title bars, amber highlights, original
  fox artwork and icons.
- Default wallpaper and sign-in background: the owner's supplied picture.
  The drawn fox wallpaper is included as an alternative.
- Nekos Pi OS Terminal profile (dark slate, amber accents, JetBrains Mono),
  Ctrl+Alt+T, welcome header with the version, Bash prompt with user@host,
  folder, Git branch and failed exit code; red prompt for root.
- First-start wizard: keyboard layout, administrator account, optional
  automatic sign-in (off by default).
- Chromium, Thunar, Mousepad, Atril (PDF), VLC, LibreOffice Writer and Calc,
  Ristretto, Galculator.
- No graphical app store or package updater; apps and updates use apt.
- English (Australia), Australia/Brisbane.
- PC preview only: VirtualBox Guest Additions (desktop follows the window
  size, 1920x1080 in full-screen, shared clipboard).
- `sudo nekos-update` applies later changes to this VM without a rebuild.

File: `dist/NekosPiOS-preview-1.ova`
SHA-256: `210e64d23b4f92a9b1cfd12b4e73bd04fa942af274aa5085a8bca23f33042a2d`
