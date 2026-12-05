# Nekos OS changelog

Changes reach an installed PC with `update` (see `docs/UPDATES.md`). A new
installer image is built when new installs should start from a newer state.

Revisions are named by stage: `alpha-1`, `alpha-2`, ... then beta, then
release.

## 0.4.13 - Battery fix, what's-new display (revision `alpha-14`)

Arrives as an update.

- **Battery plugin fix.** The battery icon code now checks that the
  panel plugin is actually installed before adding it to the taskbar.
  The missing `xfce4-power-manager-plugins` package is added to the
  package list so new installs have it.
- **What's new.** The Updates page now shows a "What's new" card with
  the changes in the installed version, read from
  `/usr/share/nekos/whats-new`.

## 0.4.12 - Battery icon, embedded settings, Graphics shortcut (revision `alpha-13`)

Arrives as an update.

- **Battery icon on laptops.** On a laptop the taskbar now shows a
  battery icon (with charging state) next to the volume icon.  On a
  desktop PC the icon is left off.  Detection uses
  `/sys/class/power_supply/BAT*` and runs once at first sign-in.
- **Settings programs open inside Nekos Settings.** Clicking Display,
  Appearance, Mouse, Keyboard, Network, Bluetooth, Sound or Power in
  More Settings now opens that program inside the same window instead
  of a separate one.  XFCE settings embed via GtkSocket; other
  programs are reparented into the window automatically.  Press
  Escape or the Back button to return to the grid.
- **Graphics shortcut in the app menu.** The Graphics settings page
  now has its own entry in the Nekos section of the fox menu, in
  addition to being inside Settings.
- **Centred version text.** The "Nekos OS / revision / copyright"
  line at the bottom of the Settings sidebar is now centred instead
  of left-aligned.

## 0.4.11 - Slower taskbar slide, multi-GPU, update changelog (revision `alpha-12`)

Arrives as an update.

- **Slower taskbar autohide.** The taskbar now slides down and back up at
  a Windows-like pace (~400 ms) instead of the near-instant XFCE default.
  A lightweight helper (`panel-slide`) replaces the built-in autohide
  with smooth sine-eased animation.
- **Task Manager shows every GPU.** On a PC with both integrated graphics
  (Intel, AMD) and a dedicated GPU (NVIDIA, AMD discrete), the
  Performance page now lists each card separately with its own
  utilisation graph, instead of picking only the primary one.
- **Update changelog.** When a Nekos OS update is available, the Updates
  page in Nekos Settings now shows what changed in that update, fetched
  from the changelog on GitHub.
- **System updates check button.** A "Check" button on the System row in
  Nekos Settings > Updates makes it easy to check for Debian package
  updates at a glance.

## 0.4.10 - NVIDIA driver fix, smooth taskbar (revision `alpha-11`)

Arrives as an update.

- **NVIDIA driver install fixed for cards like the GTX 950M.** The install
  step that checks whether `nvidia-detect` recommends a driver was looking
  for "nvidia-driver package" on a single line, but Debian's `nvidia-detect`
  now splits that across lines, so the check always failed and said "does
  not support this card" even when the card was supported. Fixed: the check
  now matches the package name alone. Mobile GPUs (950M, 960M and similar)
  and all other supported cards install correctly again.
- **Smoother taskbar.** Hover and active effects on taskbar buttons (the
  dock, the fox and the system area) now transition smoothly instead of
  snapping, matching the Windows 7 glass look more closely.

## 0.4.9 - Graphics card set-up, nickname and profile picture (revision `alpha-10`)

Arrives as an update. Sign out and back in afterwards (a restart is fine too).

- **Graphics card set-up.** Nekos Settings > Graphics lists the graphics
  card (or cards) in the PC with the driver each one is using, and has a
  drop-down, "My graphics card is". It starts on what Nekos OS detected;
  pick your card yourself if it was not recognised. The page then says
  what that card needs and offers one button for it:
  - NVIDIA GeForce GTX 750 Ti, the GTX 900 series and everything newer up
    to the RTX 40 series: **Install the NVIDIA driver**. The card is
    checked first, then the driver is installed and, with Secure Boot on,
    approved, as before.
  - Older NVIDIA cards (700 series and before): these need one of NVIDIA's
    legacy drivers, and Debian 13, which Nekos OS is built on, no longer
    provides them. There is no legacy driver to install; the open driver
    that is built in runs the desktop, video and lighter games. The page
    says so instead of leaving you to find out.
  - NVIDIA RTX 50 series: newer than the NVIDIA driver available today.
    "Check for a driver" installs it once it has arrived, and nothing
    before that.
  - AMD Radeon and Intel: the driver is part of Nekos OS and already in
    use. Nothing to install.
- **NVIDIA Settings.** NVIDIA's control panel for Linux (screens, picture
  quality, the card's temperature and fan) is installed with the driver
  and listed in the app menu. On a PC that already has the driver, the
  Graphics page has "Add NVIDIA Settings". The NVIDIA App itself is made
  for Windows only; this is its Linux counterpart.
- **A note at the first sign-in** says which graphics card the PC has and
  whether anything needs doing, with a button that goes straight to the
  Graphics page. It is shown once per account (and once after this update).
- **Nickname and profile picture.** New page: Nekos Settings > Account.
  Type a nickname and it becomes your name in the app menu and on the
  sign-in screen; the sign-in name, password and files stay the same.
  Choose a profile picture from your Pictures and Downloads (or any other
  folder); the middle of the picture is used, shown round. "Nekos fox"
  goes back to the fox. No password is asked for either. Clicking your
  name in the app menu opens this page.
- `sudo nekos-nvidia panel` adds NVIDIA Settings from the terminal;
  `nekos-nvidia status` says when a card needs a driver that is no longer
  provided.

## 0.4.8 - Neko PC as the file manager, new taskbar, Brave, own terminal (revision `alpha-9`)

Arrives as an update. Sign out and back in afterwards (a restart is fine too).
The update downloads Brave, so it takes a little longer than usual.

- **Neko PC is the file manager.** Clicking Music, Downloads or any folder
  opens it in the same window, the way Windows Explorer does: Back, Forward
  and Up buttons, an address bar you can click through or type into, a
  search box, and your folders, drives and the Bin down the left side.
  Large icons, small icons or a details list; pictures show as thumbnails.
  Right-click for Open, Open with, Cut, Copy, Paste, Rename, Delete, New
  folder, Properties. Drag files between windows and to the desktop.
  Copying and moving show a Nekos transfer window with the green bar, the
  speed and the time left, and ask what to do when a file of that name is
  already there. It opens everywhere a folder is opened (Windows+E, "show
  in folder" in the browser). The earlier file manager is no longer shown.
- **The Bin.** "Rubbish" is now "Bin". Double-click it and you see only what
  is in the Bin, with when each thing was deleted and where it came from:
  Restore, Delete permanently, Empty the Bin.
- **Desktop.** Right-click the desktop for a menu like the Windows 7 one, in
  the Nekos look: View (icon size, show icons), Sort by, Refresh, Paste, New
  (Folder, Text Document), Open Terminal here, Screen resolution,
  Personalise. Icons can be dragged where you want them and stay there.
  The Home icon is gone (Home is in Neko PC).
- **USB sticks and drives stay off the desktop.** Plugging one in shows a
  small "is plugged in" note with how much space is free; click it to open
  the drive. Drives are listed in Neko PC.
- **Taskbar.** Redesigned on the lines of the Windows 7 taskbar: taller,
  larger icons with room between them, and pinned apps and open windows
  share one row. An app that is running gets a glass tile, the one in front
  a brighter one. Right-click a button to pin or unpin it, or to close its
  windows. ChatGPT and Claude each light up their own button.
- **Brave is the web browser**, in place of the earlier one, and it opens
  links, ChatGPT and Claude. What you had in the earlier browser (bookmarks,
  passwords) is still in your home folder: Brave offers to bring it across
  under Settings > Get started > Import bookmarks and settings. You need to
  sign in to ChatGPT and Claude once more.
- **Nekos OS Terminal** is now Nekos' own program: tabs, a right-click menu
  (Copy, Paste, New tab, Find, Text size, Full screen), Ctrl+click to open a
  web address, and files dropped on it type their names. **It remembers the
  commands you typed**, also after a shutdown or restart: press the Up
  arrow, or Ctrl+R to search them.
- **App menu shows your apps.** The Linux programs that come with the system
  are hidden from the app menu; it lists the Nekos apps, your favourites and
  the apps you installed yourself. To see the Linux apps as well, turn on
  **Nekos Settings > Desktop > Show Linux apps in the app menu**. (Files
  still open in the right program when you double-click them.)
- **Wallpaper** can be changed in Nekos Settings > Desktop, or right-click
  the desktop > Personalise.

## 0.4.7 - Neko PC, Claude, Windows+Shift+S, transfer bar (revision `alpha-8`)

Arrives as an update. Sign out and back in afterwards.

- **Neko PC.** A window like "This PC": your folders, and every drive with a
  bar of how full it is and how much is free. That covers the Nekos OS drive,
  other drives inside the PC (the Windows one on a dual-boot PC), USB sticks
  and discs. Double-click to open, right-click a USB stick to remove it
  safely, and it follows drives as they are plugged in and taken out. Sizes
  are counted the way Windows counts them, so the same drive reads the same
  in both. It is on the desktop, in the app menu, and `nekos-pc` in a
  terminal.
  A drive inside the PC now opens without asking for the password (for the
  administrator signed in at the PC); formatting and partitioning still ask.
- **Claude.** A Claude button on the taskbar, next to ChatGPT, opening
  https://claude.ai/ in its own window. **Nekos Settings > Desktop** has
  "Open Claude when I sign in" under the ChatGPT switch (off by default).
- **Windows+Shift+S.** Drag over part of the screen and the picture is
  copied: paste it anywhere with Ctrl+V. A copy is kept in Pictures >
  Screenshots. (Print Screen still opens the screenshot tool.)
- **Transfer window.** Copying or moving files shows the file manager's
  transfer window with a Windows 7-style green bar: what is going where, how
  much is done, the speed and the time left, with pause and stop buttons.
  Other progress bars get the same look.

## 0.4.6 - windows in the middle, and a safe NVIDIA driver (revision `alpha-7`)

Arrives as an update. Sign out and back in afterwards.

- **New windows open in the middle of the screen.** Larger windows used to
  be tucked into the top-left corner.
- **NVIDIA driver, without the trap.** On the first real PC, installing
  NVIDIA's driver by hand left it starting to a text screen: Secure Boot
  refused the driver, and installing it had switched the basic driver off.
  Three things now stop that happening to anyone:
  - **Nekos Settings > Graphics** names the card and the driver in use, and
    for an NVIDIA card offers **Install the NVIDIA driver**. It checks the
    card is supported, builds the driver, and undoes everything if a step
    fails. With Secure Boot on it asks for the one-time approval and shows
    the blue-screen steps before the restart (and saves them to the desktop).
    The same from a terminal: `sudo nekos-nvidia install`.
  - **A start-up safety net.** If NVIDIA's driver is installed but cannot be
    used (not approved yet, or not rebuilt after a kernel update), Nekos OS
    loads the basic driver so the desktop still appears, and tells you after
    sign-in.
  - **Help on the text screen.** If the desktop ever does not start, the
    text sign-in screen now says to log in and type `nekos-rescue`, which
    offers to start the desktop again, approve or remove the NVIDIA driver,
    or restart.

## 0.4.5 - dual-boot drives and the GPU (revision `alpha-6`)

Arrives as an update. Sign out and back in afterwards.

- **Internal drives no longer get a desktop icon.** On a PC that shares its
  disk with Windows (dual boot), the Windows partition used to appear on the
  desktop. Now only drives you plug in do. The Windows partition is still
  in the file manager's side pane if you want its files, and Desktop
  Settings > Icons can bring the icons back.
- **The wallpaper survives a graphics driver change.** Installing the NVIDIA
  driver renames the monitor as the system sees it, and the Nekos wallpaper
  was only ever applied once, to the old name, so the desktop fell back to
  Debian's stock picture. Now every sign-in gives the Nekos wallpaper to any
  connected monitor that has none (a new driver, a different or second
  screen). A wallpaper you picked yourself is never replaced.
- **Task Manager shows the graphics card.** A new GPU card on the
  Performance page names the card (found on the hardware itself, so it shows
  even with no driver installed) and the driver in use. With NVIDIA's own
  driver or an AMD card it also graphs usage and shows graphics memory and
  temperature; with the basic open NVIDIA driver, Intel graphics or a
  virtual machine it says that the driver does not report those.

## 0.4.4 - the clock keeps itself right (revision `alpha-5`)

Arrives as an update, and in a new installer image. Found on the first real
PC: `update` failed there with "Not live until ..." errors.

- **The clock is set from the internet by itself** (systemd-timesyncd), a
  few seconds after the PC goes online. Until now nothing did this. A PC
  whose built-in clock was wrong (a flat clock battery, a clock Windows
  left on local time, a machine that sat unused) could not update: signed
  update files looked "not valid yet", so `update` stopped with errors.
- **`update` checks the clock first** and corrects it if it is more than two
  minutes out, saying so when it does. If it still cannot refresh the
  package lists, it now says what a wrong clock looks like and how to set it.
- The copyright line (NekoDev) now shows in Nekos Settings and
  `nekos-version`.

On a PC that is already stuck on this, set the clock once by hand, then
update:

    sudo date -s "2026-12-04 17:00"      (the real date and time)
    update

## 0.4.3 - App Store (revision `alpha-4`)

Arrives as an update. This one takes longer than usual: it downloads the
App Store and the parts Flatpak apps share (once; about 1.6 GB on disk).

- **App Store.** A new entry in the app menu (Nekos group and Favourites)
  opens **Bazaar**, a store for finding and installing apps with a few
  clicks. Apps come from Flathub as Flatpaks; `update` keeps them current
  along with everything else. If the download did not happen during the
  update (no connection, say), App Store offers it the first time it is
  opened.
- Nekos OS used to have no graphical app store on purpose. The App Store
  replaces that rule; other stores and graphical updaters are still not
  installed, and `apt` in the terminal works as before.
- **Games**: Steam, Heroic and Lutris can be installed from the App Store.
  They need Nekos OS installed on the PC itself (not a virtual machine) and
  work best with Intel or AMD graphics; see "Games" in the README.
- The installer image does not carry the App Store (it would add well over
  1 GB). A fresh install gets it the first time App Store is opened.

## 0.4.2 - new Settings and app menu (revision `alpha-3`)

Arrives as an update. Sign out and back in afterwards: the taskbar restarts
once by itself to pick up the new menu.

- **Nekos Settings is redesigned** in the same dark look as the Task
  Manager, with pages down the left: Overview (version, processor, memory),
  Updates, Desktop, Sign-in, and More settings, which opens the standard
  programs for display, sound, network and so on.
- **New app menu** behind the fox button and the Windows key, made for
  Nekos OS. On the left, two groups so it is clear what is what: **Nekos**
  (the programs made for this system, and your favourites) and **Linux
  apps** (everything else, by category). Pick one and scroll its apps on the
  right, or just type to search everything. Right-click an app to add it to
  or take it out of Favourites. Log out, Restart and Shut down are at the
  bottom. The earlier menu program stays installed but is no longer on the
  taskbar.
- **Task Manager, Performance**: the figures under each graph sit in even
  tiles, and up time reads as "1h 09m 50s".
- **Task Manager, Memory** shows the memory fitted to the PC (8 GB) as the
  total. Linux itself can use a little less, because the hardware keeps a
  slice; that part is listed as "Hardware use".
- **Task Manager, Network** blurs the IP address until you click it, so it
  is not read off the screen or caught in a screenshot by accident.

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
- **Maintenance with plain `apt`** in the terminal (the App Store came later, in 0.4.3).
