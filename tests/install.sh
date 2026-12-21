#!/usr/bin/env bash
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export HOME=$tmp/home XDG_CONFIG_HOME=$tmp/home/.config XDG_STATE_HOME=$tmp/state XDG_DATA_HOME=$tmp/share XDG_CURRENT_DESKTOP=KDE WAYLAND_DISPLAY=test
unset HYPRLAND_INSTANCE_SIGNATURE
mkdir -p "$tmp/fakes" "$XDG_CONFIG_HOME/hypr" "$XDG_CONFIG_HOME/kamikazeos"
echo original > "$XDG_CONFIG_HOME/hypr/hyprland.lua"
echo personal > "$XDG_CONFIG_HOME/kamikazeos/untouched"
for c in kitty zsh fastfetch krunner dolphin spectacle wl-copy gdbus kreadconfig6 kwriteconfig6 playerctl nmcli bluetoothctl pactl btop duf ssh curl ip;do ln -s /bin/true "$tmp/fakes/$c";done
cat >"$tmp/fakes/python3" <<'PY'
#!/bin/bash
if [[ $1 == -c ]];then exit 0;fi
if [[ $1 == */plasma.py && $2 == single ]];then
    echo '{"1":"none"}' > "$XDG_CONFIG_HOME/kamikaze-plasma/panel-visibility.json"
    exit 0
fi
if [[ $1 == */plasma.py && $2 == panels ]];then
    rm "$XDG_CONFIG_HOME/kamikaze-plasma/panel-visibility.json"
    exit 0
fi
exec /usr/bin/python3 "$@"
PY
cat >"$tmp/fakes/quickshell" <<'QS'
#!/bin/bash
exec -a "$2" sleep 40
QS
chmod +x "$tmp/fakes/"{quickshell,python3}
export PATH="$tmp/fakes:$HOME/.local/bin:$PATH"
bash install.sh --configs-only
if bash install.sh --configs-only;then exit 1;fi
kami try
test -f "$XDG_CONFIG_HOME/kamikaze-plasma/panel-visibility.json"
kami panels
test ! -e "$XDG_CONFIG_HOME/kamikaze-plasma/panel-visibility.json"
kami single
test -f "$XDG_CONFIG_HOME/kamikaze-plasma/panel-visibility.json"
kami enable
test -f "$XDG_CONFIG_HOME/autostart/kamikaze-plasma.desktop"
kami disable
test ! -e "$XDG_CONFIG_HOME/kamikaze-plasma/panel-visibility.json"
test ! -f "$XDG_CONFIG_HOME/autostart/kamikaze-plasma.desktop"
if XDG_CURRENT_DESKTOP=Hyprland kami try;then exit 1;fi
bash install.sh --uninstall
test ! -e "$XDG_CONFIG_HOME/kamikaze-plasma"
test ! -L "$HOME/.local/bin/kami"
grep -q original "$XDG_CONFIG_HOME/hypr/hyprland.lua"
grep -q personal "$XDG_CONFIG_HOME/kamikazeos/untouched"
echo 'Isolated installer checks passed.'
