#!/bin/bash
# Drive a VirtualBox VM from the host for testing: screenshots and keystrokes.
# Used to produce the screenshots and to walk through the live session and the
# installer on the image exactly as someone installing would.
#
#   tools/vmctl.sh <vm-name> shot <name>        screenshot to build/shots/<name>.png
#   tools/vmctl.sh <vm-name> type "text"        type text
#   tools/vmctl.sh <vm-name> key tab enter ...  press named keys / chords
#
# Keys: tab enter esc space up down left right backspace super
#       ctrl+alt+t alt+tab alt+f4 super+e super+d super+r super+shift+s shift+tab ctrl+alt+f1 ctrl+alt+f7
VB="/c/Program Files/Oracle/VirtualBox/VBoxManage.exe"
ROOT=$(cd "$(dirname "$0")/.." && { pwd -W 2>/dev/null || pwd; })
vm=$1; cmd=$2; shift 2

case $cmd in
    shot)
        mkdir -p "$ROOT/build/shots"
        "$VB" controlvm "$vm" screenshotpng "$ROOT/build/shots/$1.png" && echo "$ROOT/build/shots/$1.png"
        ;;
    type)
        "$VB" controlvm "$vm" keyboardputstring "$1"
        ;;
    key)
        for k in "$@"; do
            case $k in
                tab) codes="0f 8f" ;;
                shift+tab) codes="2a 0f 8f aa" ;;
                enter) codes="1c 9c" ;;
                esc) codes="01 81" ;;
                space) codes="39 b9" ;;
                backspace) codes="0e 8e" ;;
                up) codes="e0 48 e0 c8" ;;
                down) codes="e0 50 e0 d0" ;;
                left) codes="e0 4b e0 cb" ;;
                right) codes="e0 4d e0 cd" ;;
                super) codes="e0 5b e0 db" ;;
                super+e) codes="e0 5b 12 92 e0 db" ;;
                super+d) codes="e0 5b 20 a0 e0 db" ;;
                super+shift+s) codes="e0 5b 2a 1f 9f aa e0 db" ;;
                super+r) codes="e0 5b 13 93 e0 db" ;;
                ctrl+alt+t) codes="1d 38 14 94 b8 9d" ;;
                alt+tab) codes="38 0f 8f b8" ;;
                alt+tab-hold) codes="38 0f 8f" ;;
                alt-release) codes="b8" ;;
                alt+f4) codes="38 3e be b8" ;;
                ctrl+alt+f1) codes="1d 38 3b bb b8 9d" ;;
                ctrl+alt+f7) codes="1d 38 41 c1 b8 9d" ;;
                *) echo "unknown key: $k" >&2; exit 2 ;;
            esac
            # shellcheck disable=SC2086
            "$VB" controlvm "$vm" keyboardputscancode $codes
        done
        ;;
    *)
        sed -n '2,12p' "$0"; exit 2 ;;
esac
