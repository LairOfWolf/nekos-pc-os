# Updates on the PC version

An installed PC gets its updates from two places:

- **Debian**, for the system and its apps (`apt`), and Flathub for any
  Flatpak apps you added.
- **This repository**, `LairOfWolf/nekos-pc-os` on GitHub, for the Nekos
  layer: theme, layout, artwork, terminal, the Nekos tools and any added
  packages. The repository is public, so a PC needs no account and no token.

Your account, files, installed apps and browser sign-ins are kept by every
kind of update.

## For people using a PC

### In the terminal

```bash
update            # system and apps (apt), Flatpak apps, then Nekos Pi OS
update --check    # only show what is available
```

`update` and `sudo update` both work; it asks for your password.

### In Nekos Pi Settings

App menu > **Nekos Pi Settings** > **Updates**:

- **Check for updates** looks for system, Flatpak and Nekos Pi OS updates and
  shows the result. It needs no password and changes nothing.
- **Install updates** opens a window that runs the same `update` command and
  asks for your password there.

Nothing checks in the background: there is no tray icon or reminder.

### Offline, from a USB stick

**Nekos Pi Settings > Updates > Install from USB or file...**, pick a
`nekos-update.tar.gz`, and compare the checksum it shows with the one
printed where the file was made. Or in the terminal:
`sudo nekos-update /media/<you>/<stick>/nekos-update.tar.gz`. This updates
the Nekos layer only.

### After an update

Sign out and back in to see the changes. If the changelog mentions the
taskbar or desktop layout, also run `nekos-desktop-reset` after signing in,
because each account keeps its own copy of the layout.
`nekos-version` shows which revision a PC is on.

## For whoever maintains the PC version

### Publishing a change

1. Make the change under `shared/` (or `platform/pc/` for PC-only steps).
2. Give the revision a new name in `REVISION` (and a new number in `VERSION`
   when it is a release), and add an entry to `CHANGELOG.md`.
3. Commit and push to the `main` branch of `LairOfWolf/nekos-pc-os`.

From that moment every installed PC is offered the update the next time it
checks: `nekos-update` compares the `REVISION` file on GitHub with the one
installed, downloads the repository as it is on `main`, and runs
`shared/install.sh --update` from it. So `main` is the release channel:
only push to it what PCs should receive.

### Trying a change before publishing it

On Windows, in the project folder:

```powershell
.\tools\make-update.ps1 -Serve
```

It prints the bundle's SHA-256 and waits. In a VirtualBox VM running the PC
version (see `platform\pc\test-vm.ps1`):

```bash
sudo nekos-update --local
```

Check the SHA-256 matches, answer `y`, then sign out and back in. The VM
reaches the Windows side through VirtualBox's NAT network (`10.0.2.2`); the
server only listens on your own PC.

### When a new installer image is needed

Updates reach PCs that are already installed. Build a new image
(`.\platform\pc\build-iso.ps1`) when new installs should start from the
newer state, or when the change is to the installer itself, the live
session or the boot loader setup under `platform/pc/live/`.

### Taking desktop changes from the Pi version

`shared/` is the same desktop on both versions. Where the Pi version's
folder sits next to this one, a change made there can be brought across:

```powershell
git remote add pi-version ..\Neko-os-pi
```

```powershell
git fetch --no-tags pi-version
```

Then copy or cherry-pick what you want from `pi-version/main`. Never push
`pi-version` branches or tags to this repository: the Pi version's
repository is private. Four files under `shared/rootfs` differ on purpose
here, for the public update source: `etc/nekos/update.conf`,
`usr/local/bin/nekos-update`, `usr/local/bin/update` and
`usr/local/bin/nekos-settings` (the "Connect to GitHub" step is hidden).

## Where things are, if you want to look

| What | Where in `shared/` |
|---|---|
| Taskbar layout and pinned apps | `rootfs/etc/xdg/nekos/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml` |
| Window behaviour and effects | `.../xfwm4.xml` |
| Fonts, icon theme | `.../xsettings.xml` |
| Terminal colours, font, transparency | `.../xfce4-terminal.xml` |
| Terminal prompt | `rootfs/etc/nekos/bashrc` |
| Terminal banner art | `theme/make-header.py` |
| Keyboard shortcuts | `.../xfce4-keyboard-shortcuts.xml` |
| Taskbar, menu and sign-in screen styling | `theme/nekos-overrides.css` |
| Title bars and window buttons | `tools/gen-xfwm4-theme.py` (generates `rootfs/usr/share/themes/Nekos/xfwm4`) |
| Wallpaper | `artwork/wallpaper-source.png`, `artwork/nekos-wallpaper.svg` (fox) |
| Icons | `rootfs/usr/share/icons/hicolor/scalable/apps/` |
| Launchers | `rootfs/usr/share/applications/` |
| Default apps per file type | `rootfs/etc/xdg/nekos/mimeapps.list` |
| Installed apps and support libraries | `packages.list`, and `platform/pc/packages.list` for PC hardware |
| Update source | `rootfs/etc/nekos/update.conf` |
| Installer pages, look and steps | `platform/pc/live/rootfs/etc/calamares/` |
