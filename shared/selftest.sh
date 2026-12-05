#!/bin/bash
# Nekos OS self-test. Checks, on a running system, that the shared layer
# is installed the way this project says it is. It changes nothing except a
# scratch folder under /tmp.
#
#   sudo bash selftest.sh [username]
#
# With a username it also checks that account's shell behaviour.
set -u
user="${1:-}"
pass=0
fail=0

ok()   { pass=$((pass + 1)); printf '  ok    %s\n' "$1"; }
bad()  { fail=$((fail + 1)); printf '  FAIL  %s\n' "$1"; }
check() { local name=$1; shift; if "$@" >/dev/null 2>&1; then ok "$name"; else bad "$name"; fi; }
installed() { dpkg-query -W -f='${Status}' "$1" 2>/dev/null | grep -q 'ok installed'; }

echo "Release"
check "/etc/nekos-release exists" test -r /etc/nekos-release
. /etc/nekos-release 2>/dev/null
check "name is exactly 'Nekos OS'" test "${NEKOS_NAME:-}" = "Nekos OS"
check "nekos-version runs" nekos-version

echo "Region"
check "locale is en_AU.UTF-8" grep -q '^LANG=en_AU.UTF-8' /etc/default/locale
check "time zone is Australia/Brisbane" test "$(cat /etc/timezone)" = Australia/Brisbane
check "keyboard default file present" grep -q '^XKBLAYOUT=' /etc/default/keyboard

echo "Apps"
for pkg in xfce4-panel xfce4-whiskermenu-plugin xfce4-terminal thunar thunar-volman mousepad atril vlc \
           libreoffice-writer libreoffice-calc network-manager network-manager-applet blueman \
           pipewire-pulse pavucontrol lightdm bash-completion sudo git; do
    check "$pkg installed" installed "$pkg"
done
check "Brave (the web browser) is installed" test -x /usr/bin/brave-browser
check "Brave opens web links" grep -q '^x-scheme-handler/https=brave-browser.desktop' /etc/xdg/nekos/mimeapps.list
check "Brave's package source is set up" test -s /etc/apt/sources.list.d/brave-browser-release.sources
check "the earlier browser is gone" bash -c '! command -v chromium'

echo "No graphical app store or updater"
while read -r pkg; do
    if installed "$pkg"; then bad "$pkg is absent"; else ok "$pkg is absent"; fi
done < <(sed -e 's/#.*//' -e 's/[[:space:]]//g' -e '/^$/d' "$(dirname "$0")/packages-remove.list" 2>/dev/null \
         || printf '%s\n' gnome-software synaptic plasma-discover)

echo "Standard package tools"
check "apt-get can read its lists" apt-get check
check "apt search works" bash -c 'apt-cache search --names-only "^nano$" | grep -q nano'
check "apt install (simulated) resolves" apt-get install -s -y gnome-mines
check "sudo requires a password for the admin group" bash -c '! grep -rqs NOPASSWD /etc/sudoers /etc/sudoers.d'

echo "Desktop defaults"
check "Nekos config dir is first for sessions" grep -q '/etc/xdg/nekos' /etc/X11/Xsession.d/20nekos-desktop
for f in xfce4-panel xfwm4 xsettings xfce4-desktop xfce4-terminal xfce4-keyboard-shortcuts; do
    check "$f.xml is well-formed" python3 -c "import sys,xml.dom.minidom as m; m.parse('/etc/xdg/nekos/xfce4/xfconf/xfce-perchannel-xml/$f.xml')"
done
check "Nekos GTK theme built" test -s /usr/share/themes/Nekos/gtk-3.0/gtk.css
check "Nekos window theme present" test -s /usr/share/themes/Nekos/xfwm4/themerc
check "wallpaper present" test -s /usr/share/backgrounds/nekos/nekos-wallpaper.png
check "Nekos app menu is installed" test -x /usr/local/bin/nekos-menu
check "the fox button opens the Nekos menu" grep -q "nekos-menu.desktop" /etc/xdg/nekos/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml
check "the Windows key opens the Nekos menu" grep -q 'Super_L.*"nekos-menu"' /etc/xdg/nekos/xfce4/xfconf/xfce-perchannel-xml/xfce4-keyboard-shortcuts.xml
check "Nekos look module is installed" test -s /usr/local/lib/nekos/nekos_ui.py
check "Bin icon is installed" test -s /usr/share/icons/Nekos/48x48/places/user-trash.png
check "paw pointer is installed" test -s /usr/share/icons/Nekos/cursors/left_ptr
check "paw pointer is the system default" grep -q "Inherits=Nekos" /usr/share/icons/default/index.theme
check "icon and pointer theme is the default" grep -q 'IconThemeName.*"Nekos"' /etc/xdg/nekos/xfce4/xfconf/xfce-perchannel-xml/xsettings.xml
check "installer media is kept off the desktop" test -s /etc/udev/rules.d/90-nekos-installer-media.rules
for icon in nekos-fox nekos-start nekos-terminal nekos-chatgpt nekos-claude nekos-pc; do
    check "icon $icon" test -s "/usr/share/icons/hicolor/scalable/apps/$icon.svg"
done
for d in nekos-terminal nekos-chatgpt nekos-claude nekos-pc nekos-settings; do
    check "launcher $d.desktop" test -s "/usr/share/applications/$d.desktop"
done
check "ChatGPT shortcut targets https://chatgpt.com/" grep -q ' nekos-chatgpt https://chatgpt.com/ ' /usr/local/bin/nekos-chatgpt
check "Claude shortcut targets https://claude.ai/" grep -q ' nekos-claude https://claude.ai/ ' /usr/local/bin/nekos-claude
check "the taskbar has the dock" grep -q 'plugin-15" type="string" value="docklike"' /etc/xdg/nekos/xfce4/xfconf/xfce-perchannel-xml/xfce4-panel.xml
check "the dock is installed" test -s /usr/lib/x86_64-linux-gnu/xfce4/panel/plugins/libdocklike.so
check "Brave, ChatGPT, Claude, Neko PC and the terminal are pinned" grep -q '^pinned=brave-browser;nekos-chatgpt;nekos-claude;nekos-pc;nekos-terminal;' /etc/xdg/nekos/xfce4/panel/docklike.rc
check "ChatGPT and Claude get their own taskbar button" bash -c 'test -x /usr/local/lib/nekos/webapp && command -v xdotool'
check "Claude autostart is off by default" bash -c '! ls /etc/xdg/autostart/ /etc/skel/.config/autostart/ 2>/dev/null | grep -qi claude'
check "Neko PC is installed" test -x /usr/local/bin/nekos-pc
for program in /usr/local/bin/nekos-pc /usr/local/bin/nekos-desktop /usr/local/bin/nekos-terminal \
               /usr/local/bin/nekos-menu /usr/local/bin/nekos-settings /usr/local/lib/nekos/nekos_files.py \
               /usr/local/lib/nekos/nekos_ui.py /usr/local/lib/nekos/nekos_gpu.py /usr/local/lib/nekos/gpu-offer; do
    check "${program##*/} has no mistakes in it" python3 -c 'import ast, sys; ast.parse(open(sys.argv[1]).read())' "$program"
done
check "the parts the Nekos programs are built on are installed" python3 -c '
import gi
for name, version in (("Gtk", "3.0"), ("Vte", "2.91"), ("Notify", "0.7"), ("Xfconf", "0")):
    gi.require_version(name, version)
from gi.repository import Gtk, Vte, Notify, Xfconf'
check "Neko PC is the file manager" grep -q '^inode/directory=nekos-pc.desktop' /etc/xdg/nekos/mimeapps.list
check "Neko PC answers 'show in folder'" grep -q 'nekos-pc' /usr/local/share/dbus-1/services/org.freedesktop.FileManager1.service
check "the earlier file manager is not in the menu" grep -q '^NoDisplay=true' /usr/local/share/applications/thunar.desktop
check "the Nekos desktop starts with the session" bash -c 'test -x /usr/local/lib/nekos/desktop-session && grep -q desktop-session /etc/xdg/nekos/xfce4/xfconf/xfce-perchannel-xml/xfce4-session.xml'
check "no Home icon and no drive icons on the desktop" bash -c '! grep -q "show-home\|show-removable" /usr/local/bin/nekos-desktop && grep -q "show-home.*false" /etc/xdg/nekos/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml'
check "the terminal remembers commands after a restart" grep -q '^    history -a$' /etc/nekos/bashrc
check "the app menu knows which apps are Linux's own" test -s /etc/nekos/builtin-apps.list
check "Windows+Shift+S takes a picture of part of the screen" grep -q 'Super&gt;s" type="string" value="nekos-snip"' /etc/xdg/nekos/xfce4/xfconf/xfce-perchannel-xml/xfce4-keyboard-shortcuts.xml
check "the screenshot tools are installed" bash -c 'test -x /usr/local/bin/nekos-snip && test -x /usr/local/lib/nekos/snip-save && command -v xclip && command -v xfce4-screenshooter'
check "transfer window has the green bar" grep -q 'progressbar progress' /usr/share/themes/Nekos/gtk-3.0/gtk.css
check "ChatGPT autostart is off by default" bash -c '! ls /etc/xdg/autostart/ /etc/skel/.config/autostart/ 2>/dev/null | grep -qi chatgpt'
check "Ctrl+Alt+T opens the Nekos terminal" grep -q 'Alt&gt;t" type="string" value="nekos-terminal"' \
    /etc/xdg/nekos/xfce4/xfconf/xfce-perchannel-xml/xfce4-keyboard-shortcuts.xml

check "settings app is named Nekos Settings" grep -qx 'Name=Nekos Settings' /usr/share/applications/nekos-settings.desktop
check "terminal banner art is generated" test -s /etc/nekos/header.ansi

echo "Apps from outside apt (support only)"
for pkg in flatpak libfuse2t64 xdg-desktop-portal-gtk qt5-gtk-platformtheme gnome-keyring; do
    check "$pkg installed" installed "$pkg"
done
check "Flathub source is configured" bash -c 'flatpak remotes --system | grep -q "^flathub"'
check "App Store launcher is installed" test -x /usr/local/bin/nekos-appstore
check "the clock is kept right from the internet" systemctl is-enabled --quiet systemd-timesyncd.service
check "update can correct a wrong clock" test -x /usr/local/lib/nekos/clock-check
check "new windows open in the middle" grep -q 'placement_ratio.*"100"' /etc/xdg/nekos/xfce4/xfconf/xfce-perchannel-xml/xfwm4.xml
check "NVIDIA driver tool is installed" test -x /usr/local/bin/nekos-nvidia
check "the graphics tool reports which driver suits the card" bash -c 'nekos-nvidia status --machine | grep -q "^SUPPORT="'
check "a GTX 1060 is known to work with the NVIDIA driver" bash -c 'NEKOS_NVIDIA_PRETEND_CARD=1 NEKOS_NVIDIA_PRETEND_NAME="NVIDIA GeForce GTX 1060 6GB" nekos-nvidia status --machine | grep -qx "SUPPORT=current"'
check "a GTX 950M is known to work with the NVIDIA driver" bash -c 'NEKOS_NVIDIA_PRETEND_CARD=1 NEKOS_NVIDIA_PRETEND_NAME="NVIDIA GeForce GTX 950M" nekos-nvidia status --machine | grep -qx "SUPPORT=current"'
check "a GT 710 is known to need an older driver" bash -c 'NEKOS_NVIDIA_PRETEND_CARD=1 NEKOS_NVIDIA_PRETEND_NAME="NVIDIA GeForce GT 710" nekos-nvidia status --machine | grep -qx "SUPPORT=older"'
check "an RTX 5070 is known to be newer than the driver" bash -c 'NEKOS_NVIDIA_PRETEND_CARD=1 NEKOS_NVIDIA_PRETEND_NAME="NVIDIA GeForce RTX 5070" nekos-nvidia status --machine | grep -qx "SUPPORT=newer"'
check "the graphics card note for the first sign-in is installed" bash -c 'test -x /usr/local/lib/nekos/gpu-offer && grep -q gpu-offer /usr/local/bin/nekos-session-init'
check "Nekos Settings finds the graphics cards" python3 -c '
import sys
sys.path.insert(0, "/usr/local/lib/nekos")
import nekos_gpu as gpu
facts, found = gpu.nvidia_facts(), gpu.cards()
assert "STATE" in facts and gpu.detected_kind(facts, found) and gpu.main_name(facts, found)'
check "Nekos Settings has the Account page" grep -q "def page_account" /usr/local/bin/nekos-settings
check "the account service (nickname and picture) is installed" bash -c 'test -s /usr/share/dbus-1/system-services/org.freedesktop.Accounts.service'
check "your own nickname and picture need no password" bash -c 'pkaction --verbose --action-id org.freedesktop.accounts.change-own-user-data | grep -q "implicit active: *yes"'
check "graphics safety net runs at start-up" systemctl is-enabled --quiet nekos-gpu-fallback.service
check "text-screen help is installed" test -x /usr/local/bin/nekos-rescue
check "the text sign-in screen points to the help" grep -q nekos-rescue /etc/issue
check "internal drives get no desktop icon" grep -q 'show-device-fixed.*"false"' /etc/xdg/nekos/xfce4/xfconf/xfce-perchannel-xml/xfce4-desktop.xml
check "no Flatpak apps are pre-installed besides the App Store" bash -c 'test -z "$(flatpak list --system --app --columns=application 2>/dev/null | grep -v "^io.github.kolunmi.Bazaar$")"'
check ".deb files open with the apt installer" grep -q 'debian.binary-package=nekos-deb-install.desktop' /etc/xdg/nekos/mimeapps.list
check "AppImage files open with the runner" grep -q 'vnd.appimage=nekos-appimage-run.desktop' /etc/xdg/nekos/mimeapps.list
check "Qt apps are told to use the GTK look" grep -q 'QT_QPA_PLATFORMTHEME' /etc/X11/Xsession.d/20nekos-desktop

echo "Updates"
check "update repository is configured" grep -q '^NEKOS_UPDATE_REPO="[^"]\+/[^"]\+"' /etc/nekos/update.conf
check "no access token ships in the image" bash -c 'test ! -e /etc/nekos/update-token || test -n "'"$user"'"'
check "nekos-update explains itself" bash -c 'nekos-update --help | grep -q GitHub'
check "the one-command 'update' is installed" bash -c 'update --help | grep -q nekos-update'
check "Nekos Settings has an Updates section" grep -q 'Check for updates' /usr/local/bin/nekos-settings
check "update check service is present and has no timer" bash -c 'test -s /etc/systemd/system/nekos-update-check.service && ! ls /etc/systemd/system/nekos-update-check.timer 2>/dev/null'
check "checking for updates needs no password, installing does" bash -c 'grep -q nekos-update-check.service /etc/polkit-1/rules.d/50-nekos-update-check.rules && ! grep -q "sudo\|pkexec" /etc/systemd/system/nekos-update-check.service'
check "Task Manager is installed" test -x /usr/local/bin/nekos-taskmanager
check "Task Manager's parts are installed" python3 -c 'import psutil, gi; gi.require_version("Wnck", "3.0"); gi.require_foreign("cairo")'
check "Task Manager is in the app menu" grep -qx 'Name=Task Manager' /usr/share/applications/nekos-taskmanager.desktop
check "the Xfce task manager launcher is hidden (one Task Manager in the menu)" grep -q '^NoDisplay=true' /usr/local/share/applications/xfce4-taskmanager.desktop
check "Ctrl+Shift+Esc opens the Task Manager" grep -q 'Escape" type="string" value="nekos-taskmanager"'     /etc/xdg/nekos/xfce4/xfconf/xfce-perchannel-xml/xfce4-keyboard-shortcuts.xml
check "no update status ships in the image" bash -c 'test ! -e /var/lib/nekos/update-status || test -n "'"$user"'"'

echo "Services"
check "sign-in screen enabled" systemctl is-enabled lightdm.service
check "NetworkManager enabled" systemctl is-enabled NetworkManager.service
check "graphical boot is the default" test "$(systemctl get-default)" = graphical.target
check "automatic sign-in is off unless chosen" bash -c 'test ! -e /etc/lightdm/lightdm.conf.d/60-nekos-autologin.conf || test -n "'"$user"'"'

echo "Shell"
check "prompt hook in /etc/bash.bashrc" grep -q '/etc/nekos/bashrc' /etc/bash.bashrc
check "non-interactive shells are untouched" bash -c 'test -z "$(bash -c "declare -F __nekos_prompt")"'
check "scripts see no prompt output" bash -c 'test "$(bash -c "echo hello")" = hello'
check "interactive shell defines the prompt" bash -c 'bash -ic "declare -F __nekos_prompt" 2>/dev/null | grep -q __nekos_prompt'
check "interactive shell has completion" bash -c 'bash -ic "declare -F _comp_initialize || declare -F _init_completion" 2>/dev/null | grep -q .'
check "history is appended, not overwritten" bash -c 'bash -ic "shopt histappend" 2>/dev/null | grep -q on'

scratch=$(mktemp -d /tmp/nekos-selftest.XXXXXX)
git init -q -b demo-branch "$scratch/repo" 2>/dev/null
prompt_of() { # $1 = folder, $2 = command to run first
    (cd "$1" && NEKOS_HEADER_SHOWN=1 bash --norc -ic ". /etc/nekos/bashrc; $2; __nekos_prompt; printf '%s' \"\$PS1\"" 2>/dev/null)
}
p=$(prompt_of "$scratch" true)
case $p in *'\u@\h'*'\w'*) ok "prompt shows user@host and folder" ;; *) bad "prompt shows user@host and folder" ;; esac
case $p in *'['*']'*'$ ') bad "no exit code after success" ;; *) ok "no exit code after success" ;; esac
p=$(prompt_of "$scratch" false)
case $p in *'[1]'*) ok "exit code shown after a failed command" ;; *) bad "exit code shown after a failed command" ;; esac
p=$(prompt_of "$scratch/repo" true)
case $p in *'(demo-branch)'*) ok "Git branch shown inside a repository" ;; *) bad "Git branch shown inside a repository" ;; esac
p=$(prompt_of "$scratch" true)
case $p in *'(demo-branch)'*) bad "no Git branch outside a repository" ;; *) ok "no Git branch outside a repository" ;; esac
rootp=$(prompt_of "$scratch" true)
case $rootp in *'#'*) ok "root prompt uses its own colour and #" ;; *) bad "root prompt uses its own colour and #" ;; esac
# Every escape sequence must be inside \[ \] or long lines wrap wrongly.
stripped=$(printf '%s' "$rootp" | sed -e 's/\\\[[^]]*\\\]//g')
case $stripped in *$'\e'*|*'\e'*) bad "prompt colours are width-safe" ;; *) ok "prompt colours are width-safe" ;; esac
hdr=$(cd "$scratch" && HOME=$scratch SUDO_USER= SSH_CONNECTION= SSH_TTY= script -qec 'env -u NEKOS_HEADER_SHOWN -u SUDO_USER -u SSH_CONNECTION -u SSH_TTY bash --norc -ic ". /etc/nekos/bashrc" ' /dev/null 2>/dev/null)
case $hdr in *"Nekos OS"*"${NEKOS_VERSION:-x}"*) ok "welcome header shows name and version" ;; *) bad "welcome header shows name and version" ;; esac
# The colourful two-line prompt used in the Nekos OS Terminal. TERM=dumb leaves
# out the window-title code, whose "]" would confuse the width check below.
rich_of() { # $1 = folder, $2 = command to run first
    (cd "$1" && NEKOS_HEADER_SHOWN=1 COLORTERM=truecolor LANG=en_AU.UTF-8 TERM=dumb \
        bash --norc -ic ". /etc/nekos/bashrc; $2; __nekos_prompt; printf '%s' \"\$PS1\"" 2>/dev/null)
}
p=$(rich_of "$scratch/repo" false)
case $p in *'\u@\h'*'\w'*'demo-branch'*' 1 '*) ok "colour prompt shows user@host, folder, branch and exit code" ;; *) bad "colour prompt shows user@host, folder, branch and exit code" ;; esac
case $p in *$'\n'*) ok "colour prompt uses two lines" ;; *) bad "colour prompt uses two lines" ;; esac
case $p in *'#'*) ok "colour root prompt ends in #" ;; *) bad "colour root prompt ends in #" ;; esac
stripped=$(printf '%s' "$p" | sed -e 's/\\\[[^]]*\\\]//g')
case $stripped in *$'\e'*|*'\e'*) bad "colour prompt escapes are width-safe" ;; *) ok "colour prompt escapes are width-safe" ;; esac
p=$(cd "$scratch" && NEKOS_PROMPT=plain NEKOS_HEADER_SHOWN=1 COLORTERM=truecolor LANG=en_AU.UTF-8 bash --norc -ic ". /etc/nekos/bashrc; __nekos_prompt; printf '%s' \"\$PS1\"" 2>/dev/null)
case $p in *$'\n'*) bad "NEKOS_PROMPT=plain gives the one-line prompt" ;; *) ok "NEKOS_PROMPT=plain gives the one-line prompt" ;; esac

mkdir -p "$scratch/.config/nekos" && : > "$scratch/.config/nekos/no-header"
hdr=$(cd "$scratch" && script -qec "env -u NEKOS_HEADER_SHOWN -u SUDO_USER -u SSH_CONNECTION -u SSH_TTY HOME=$scratch bash --norc -ic '. /etc/nekos/bashrc'" /dev/null 2>/dev/null)
case $hdr in *"Nekos OS"*) bad "nekos-header off hides the header" ;; *) ok "nekos-header off hides the header" ;; esac
rm -rf "$scratch"

if [ -n "$user" ] && id "$user" >/dev/null 2>&1; then
    echo "Account: $user"
    check "$user is a regular account (not root)" test "$(id -u "$user")" -ge 1000
    check "$user can use sudo" bash -c "id -nG '$user' | tr ' ' '\n' | grep -qx sudo"
    check "$user has a home folder" test -d "$(getent passwd "$user" | cut -d: -f6)"
    p=$(su - "$user" -c "NEKOS_HEADER_SHOWN=1 bash -ic '__nekos_prompt; printf %s \"\$PS1\"'" 2>/dev/null)
    case $p in *'\u@\h'*'$ ') ok "$user gets the Nekos prompt ending in \$" ;; *) bad "$user gets the Nekos prompt ending in \$" ;; esac
fi

echo
echo "Passed: $pass   Failed: $fail"
[ "$fail" -eq 0 ]
