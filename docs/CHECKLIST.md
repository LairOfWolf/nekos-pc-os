# Checklist

Work through this on a PC started from the USB stick, and again after
installing (see [PC-INSTALL.md](PC-INSTALL.md)), or in a test VM
(`platform\pc\test-vm.ps1`). Tick what works and note anything you want
changed.

## 1. From the USB stick, and installing

- [ ] The start menu shows the fox and "Nekos OS", and starts by itself
      after ten seconds.
- [ ] The desktop appears without asking for a password, with
      **Install Nekos OS** on it.
- [ ] On a real PC: the screen is at its full resolution, sound plays, the
      touchpad works, and the network icon lists your Wi-Fi.
- [ ] The installer runs through: language, location, keyboard, disk, your
      account, summary, and a last question before it writes anything.
- [ ] After the restart the PC starts from its own drive into the sign-in
      screen (or the desktop, if you chose automatic sign-in), with the
      account you made.
- [ ] On a PC that kept Windows: the start menu lists Windows as well.

## 2. Desktop

- [ ] Bottom taskbar: fox menu button, then Brave, ChatGPT, Claude, Neko PC and
      Terminal; on the right the tray (network, Bluetooth, volume), clock, and
      Show Desktop at the far end. Starting an app lights up its button; an
      app that is not pinned gets a button while it runs.
- [ ] The desktop shows Neko PC and the Bin, and no Home icon. Right-click
      the desktop: View, Sort by, Refresh, Paste, New, Personalise.
- [ ] The app menu lists Nekos apps only. Turn on **Nekos Settings > Desktop >
      Show Linux apps in the app menu**: the LINUX APPS group appears.
- [ ] The fox button (or the Windows key) opens the app menu; typing searches.
- [ ] Alt+Tab switches windows; minimise, maximise and close are at the top
      right of each window; Super+D or the Show Desktop button hides everything.
- [ ] Dragging a window to the left or right screen edge snaps it to half.

## 3. ChatGPT

- [ ] Click the ChatGPT taskbar icon. https://chatgpt.com/ opens in its own window.
- [ ] Sign in with your own account. Close the window, reopen it: still signed in.
- [ ] ChatGPT does **not** open by itself at sign-in (it is off by default).
      Optional: turn it on in **Nekos Settings**, sign out and in, then
      turn it off again.

- [ ] Click the Claude taskbar icon. https://claude.ai/ opens in its own window.
      It has its own switch in **Nekos Settings**, off by default.

## 4. Files

- [ ] Open **Neko PC** (desktop icon, taskbar or Windows+E). Folders are at
      the top; under them every drive with a bar and "free of" line. On a PC
      that kept Windows, its drive is listed too.
- [ ] Double-click Downloads: it opens in the same window. Back returns.
      The side pane lists the folders, the drives and the Bin.
- [ ] Plug in a USB stick. A small "is plugged in" note appears; no icon
      appears on the desktop. The stick is listed in Neko PC; right-click
      it > Remove safely.
- [ ] Copy a large file to the USB stick. A transfer window with a green
      bar shows the progress, speed and time left.
- [ ] Delete a file, then double-click the Bin on the desktop: only the
      deleted file is listed. Restore puts it back.
- [ ] Press Windows+Shift+S, drag over part of the screen, then paste with
      Ctrl+V into a document or chat. A copy is in Pictures > Screenshots.

## 5. Change the wallpaper

- [ ] Right-click the desktop > Personalise > Wallpaper > Choose a picture
      (the drawn fox wallpaper is in `/usr/share/backgrounds/nekos`).
- [ ] Switch back to the one you prefer.

## 6. Install and launch an app with apt

Open the terminal (taskbar icon or Ctrl+Alt+T):

```bash
apt search mines
sudo apt update
sudo apt install gnome-mines
```

- [ ] `sudo` asks for your password.
- [ ] After it finishes, open the app menu and type "mines". **Mines** is
      listed (under Games) and starts.
- [ ] `sudo apt remove gnome-mines` removes it and it leaves the menu.
- [ ] `sudo apt upgrade` runs (it may report nothing to do).

## 7. Terminal

- [ ] The banner shows "NEKOS OS" in gradient block letters with the version.
- [ ] The prompt is two lines of coloured blocks: `you@your-pc-name`, then the
      current folder.
- [ ] `false` then Enter: the next prompt has a crimson block with the exit code 1.
- [ ] `git init /tmp/demo && cd /tmp/demo`: a violet block shows `master` or `main`.
- [ ] `sudo -i`: the root block is crimson and the prompt ends in a red `#`.
      `exit` to leave.
- [ ] `nekos-header off`, open a new terminal: no banner. `nekos-header on` restores it.
- [ ] Right-click in the terminal > Show Menubar brings the menu bar back if you want it.
- [ ] Up-arrow recalls earlier commands; Tab completes commands and paths;
      a very long command wraps onto the next line and edits correctly.

## 7b. Apps from outside apt (nothing is pre-installed)

- [ ] Download any `.deb` built for this computer, double-click it in Files:
      a terminal shows what it is and asks before running `sudo apt install`.
- [ ] Double-click an `.AppImage`: it asks once, then starts.
- [ ] `flatpak install flathub org.gnome.Mines` installs from Flathub, and
      Mines appears in the app menu. `flatpak uninstall org.gnome.Mines`
      removes it.

These need the Intel/AMD (amd64, x86-64) download of an app; files built for
ARM computers are refused with an explanation.

## 7b2. App Store

- [ ] **App Store** is in the app menu's Nekos group and Favourites. It opens
      Bazaar (on a PC that does not have it yet, it offers to download it).
- [ ] Search for an app, install it, and it appears in the app menu.
      Removing it in the App Store takes it out again.

## 7c. Updates

See [UPDATES.md](UPDATES.md). No account or token is needed.

- [ ] `sudo nekos-update --check` shows the installed and available revision.
- [ ] `update --check` in the terminal lists system, Flatpak and Nekos OS
      updates in one go, and `update` installs them.
- [ ] Nekos Settings > Updates > **Check for updates** shows a result
      without asking for a password.
- [ ] **Install updates** opens a window, asks for your password and runs.
- [ ] **Install from USB or file...** installs a `nekos-update.tar.gz` made
      with `tools\make-update.ps1`.

## 7d. Task Manager

- [ ] **Ctrl+Shift+Esc** opens **Task Manager** (also in the app menu).
- [ ] **Processes**: open apps are listed under *Apps*; the arrow beside an app
      shows its processes. CPU and Memory columns change every two seconds and
      busier rows are tinted warmer.
- [ ] Click the **CPU** or **Memory** heading: the list sorts by it.
- [ ] Type in **Search by name**: the list narrows; Esc clears it.
- [ ] Open the Calculator, select it in Task Manager, press **End task**: it closes.
- [ ] **Performance**: the CPU graph moves; clicking Memory, Disk and Network
      shows their graphs, and **Temperature** where the PC reports one.
- [ ] **Startup apps** lists what starts at sign-in, each with a switch.

## 7e. Your name, your picture, your graphics card

- [ ] **Nekos Settings > Account**: type a nickname and press Save. The app
      menu shows it at the bottom left straight away; no password is asked.
- [ ] **Choose a picture...**, click one: it appears round on the page and in
      the app menu. **Nekos fox** puts the fox back.
- [ ] Sign out: the sign-in screen shows the nickname and the picture. The
      sign-in name and password are the ones from before.
- [ ] **Nekos Settings > Graphics** lists the graphics card with the driver
      in use. The drop-down "My graphics card is" starts on "Detected
      automatically"; each other choice explains what that card needs.
- [ ] On a PC with an NVIDIA card (GTX 750 Ti, GTX 900 series or newer): a
      note at the first sign-in names the card; **Install the NVIDIA
      driver...** installs it, and afterwards **NVIDIA Settings** opens from
      the same page and from the app menu.

## 8. Do changes survive a restart?

- [ ] Restart from the app menu (power button at the bottom) > Restart.
- [ ] After signing in again: your wallpaper choice, the app you installed,
      your browser sign-in and any files you saved are still there.
- [ ] In the terminal, the Up arrow brings back the commands typed before
      the restart.

## 9. Everyday apps

- [ ] Brave plays a video with sound (check the taskbar volume icon).
- [ ] LibreOffice Writer and Calc open and save a document in Documents.
- [ ] A PDF opens in the document viewer; a video file opens in VLC.
- [ ] Settings (app menu) shows Display, Keyboard, Network (Advanced Network
      Configuration), Bluetooth Manager and audio (PulseAudio Volume Control).

## What a test VM cannot tell you

A VM uses virtual graphics, sound and network. Whether a particular PC's
Wi-Fi, Bluetooth, graphics card, sound, touchpad, sleep and battery
reporting work can only be checked on that PC, most easily from the USB
stick before installing.
