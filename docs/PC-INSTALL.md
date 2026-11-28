# Installing Nekos Pi OS on a PC

The PC version comes as one file, `NekosPiOS-<version>-<revision>-pc-amd64.iso`.
Written to a USB stick, it starts a PC straight into the Nekos desktop
without changing anything on that PC. From there you can look around, and
install it to the PC's own drive if you want to keep it.

| | |
|---|---|
| For | 64-bit Intel or AMD PCs and laptops (most PCs made since about 2010) |
| Needs | 4 GB of memory (2 GB works, slowly), a 16 GB or larger drive to install to, a USB stick of 4 GB or more |
| Starts on | UEFI PCs, with Secure Boot on or off, and older BIOS PCs |
| Base | Debian 13 "trixie", with Debian's firmware for graphics, sound, Wi-Fi and Bluetooth |
| Network | Not needed to install. Needed afterwards for updates |

## 1. Download and check the file

Get the image from the
[latest release](https://github.com/LairOfWolf/nekos-pc-os/releases/latest):
under Assets, the file ending in `-pc-amd64.iso`, and the `.sha256` file
next to it.

In PowerShell, in the folder that holds the image:

```powershell
Get-FileHash .\NekosPiOS-*-pc-amd64.iso -Algorithm SHA256
```

The long code must match the one in the `.sha256` file next to it.

## 2. Write it to a USB stick

Everything on the stick is erased. Use a tool that writes the image as-is:

- **balenaEtcher** or **Raspberry Pi Imager** ("Use custom" image): choose the
  `.iso`, choose the stick, write.
- **Rufus**: choose the `.iso`; if it asks, pick **DD Image mode**.

Double-check the drive you pick is the USB stick. These tools erase whatever
drive they are pointed at.

## 3. Start the PC from the stick

1. Plug the stick in and switch the PC on.
2. Open the PC's boot menu while it starts. The key depends on the maker:
   often **F12**, **F9**, **F8**, **Esc** or **F2**.
3. Choose the USB stick. Secure Boot can stay on.
4. In the Nekos menu, press Enter on **Nekos Pi OS: try it or install it**.
   If the screen stays black after that, restart and choose
   **Nekos Pi OS in safe graphics mode**.

After a short wait the Nekos desktop appears. This is the "live" session: it
runs from the stick and memory only. Nothing is saved, and the PC's own
drive is untouched until you run the installer. Use it to check that the
screen, sound, Wi-Fi, touchpad and keyboard work on this PC.

## 4. Install

Double-click **Install Nekos Pi OS** on the desktop (it is also in the app
menu under System). The installer asks, in order:

1. **Language**, then **location** (sets the clock) and **keyboard**.
2. **Where to install.** This is the step that matters:
   - **Erase disk** gives the whole drive to Nekos Pi OS. Everything on that
     drive is deleted, Windows included.
   - **Install alongside** keeps what is there (Windows, for example) and
     makes room next to it. You pick at each start which one to run.
   - **Replace a partition** and **Manual partitioning** are for people who
     know how they want the drive laid out.

   Check the drive named at the top of the page is the one you mean.
   The box **Encrypt system** protects everything with a passphrase you type
   at each start.
3. **Your name, a username and a password.** This account is the
   administrator (it can use `sudo`). You can tick automatic sign-in.
4. A **summary**, and one last question before anything is written.

Copying takes a few minutes. When it has finished, leave **Restart now**
ticked, press **Done**, and pull the stick out when the PC restarts.

Back up anything you care about before installing on a PC that has files on
it. Shrinking or erasing drives cannot be undone.

## 5. First start

The PC starts into the Nekos sign-in screen (or straight to the desktop with
automatic sign-in). Connect to Wi-Fi from the network icon in the taskbar,
then open the terminal and run:

```bash
update
```

That brings everything up to date in one go: Debian's packages, any Flatpak
apps, and Nekos Pi OS itself. No account or token is needed. More in
[UPDATES.md](UPDATES.md).

## Trying it without a spare PC

The same file starts in a VirtualBox VM. From PowerShell in the project
folder:

```powershell
.\platform\pc\test-vm.ps1
```

This makes a throw-away VM with an empty virtual disk and the image in its
DVD drive. `-Firmware bios` tries the older BIOS route, `-SecureBoot` turns
Secure Boot on, `-Remove` deletes the VM again. After installing, take the
image out of the VM's DVD drive (Devices > Optical Drives) before it
restarts, as you would pull out the USB stick.
