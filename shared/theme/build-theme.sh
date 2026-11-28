#!/bin/bash
# Builds the "Nekos" GTK theme in /usr/share/themes/Nekos.
#
# The widget theme starts from Debian's Greybird theme (a light, low-cost GTK
# theme), with its blue accent recoloured to Nekos amber and the taskbar, app
# menu and window-switcher styling from nekos-overrides.css added on top.
# The window frames (title bars, borders, buttons) are Nekos originals that
# come from shared/rootfs/usr/share/themes/Nekos/xfwm4 and are left alone here.
set -euo pipefail

HERE=$(cd "$(dirname "$0")" && pwd)
BASE=/usr/share/themes/Greybird
DEST=/usr/share/themes/Nekos

[ -d "$BASE/gtk-3.0" ] || { echo "greybird-gtk-theme is not installed" >&2; exit 1; }
mkdir -p "$DEST"

for part in gtk-2.0 gtk-3.0 gtk-4.0; do
    rm -rf "${DEST:?}/$part"
    if [ -d "$BASE/$part" ]; then
        cp -rL "$BASE/$part" "$DEST/$part"
    fi
done

# Recolour: the base theme's accent blues become Nekos amber (see recolour.py).
find "$DEST"/gtk-* -type f \( -name '*.css' -o -name 'gtkrc*' -o -name '*.rc' -o -name '*.svg' -o -name '*.png' \) -print0 \
    | xargs -0 -r python3 "$HERE/recolour.py"

for css in "$DEST"/gtk-3.0/gtk.css "$DEST"/gtk-3.0/gtk-dark.css; do
    [ -f "$css" ] || continue
    printf '\n/* ===== Nekos Pi OS overrides ===== */\n' >> "$css"
    cat "$HERE/nekos-overrides.css" >> "$css"
done

cat > "$DEST/index.theme" <<'EOF'
[Desktop Entry]
Type=X-GNOME-Metatheme
Name=Nekos
Comment=Nekos Pi OS: slate blue with warm amber highlights
Encoding=UTF-8

[X-GNOME-Metatheme]
GtkTheme=Nekos
MetacityTheme=Nekos
IconTheme=elementary-xfce
CursorTheme=Adwaita
ButtonLayout=menu:minimize,maximize,close
EOF
