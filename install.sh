#!/usr/bin/env bash
set -euo pipefail
umask 077
src="$(cd "$(dirname "$0")" && pwd)"
cfg="${XDG_CONFIG_HOME:-$HOME/.config}"
base="$cfg/kamikaze-plasma"
link="$HOME/.local/bin/kami"
apps="${XDG_DATA_HOME:-$HOME/.local/share}/applications"
state="${XDG_STATE_HOME:-$HOME/.local/state}/kamikaze-plasma"
cmds=(dashboard walls terminal files study)
[[ $EUID -ne 0 ]] || { echo 'Run as yourself, without sudo.';exit 1; }
[[ "$cfg" =~ ^/[a-zA-Z0-9._/\ -]+$ ]] || { echo "Unsupported configuration path";exit 1; }
check(){
  local missing=0
  for x in quickshell kitty zsh fastfetch krunner dolphin spectacle wl-copy gdbus kreadconfig6 kwriteconfig6 playerctl nmcli bluetoothctl pactl btop duf ssh curl ip;do
    command -v "$x" >/dev/null || { echo "Missing: $x";missing=1; }
  done
  python3 -c 'import dbus, tkinter, PIL, PyQt6.QtWidgets' || missing=1
  return "$missing"
}
case "${1:---check}" in
 --check) check; echo "Dependencies found.";exit ;;
 --uninstall)
   [[ -f "$base/.kami-plasma2" ]] || { echo "No managed Plasma install.";exit 1; }
   "$base/bin/kami" restore
   mkdir -p "$state"
   archive=$(mktemp -d "$state/removed.XXXXXXXX")
   for c in "${cmds[@]}";do f="$apps/kamikaze-plasma-$c.desktop"; if [[ -f "$f" ]] && grep -qx 'X-Kami-Owner=Plasma2' "$f";then mv "$f" "$archive/";fi;done
   if [[ $(readlink "$link" || true) == "$base/bin/kami" ]];then rm "$link";fi
   mv "$base" "$archive/config"
   echo "Archived settings at $archive";exit ;;
 --install|--configs-only) ;;
 *) echo 'Use --check, --install, --configs-only or --uninstall';exit 2 ;;
esac
for f in "$base" "$link" "$cfg/autostart/kamikaze-plasma.desktop" "${cmds[@]}";do
  if [[ "$f" != /* ]];then f="$apps/kamikaze-plasma-$f.desktop";fi
  [[ ! -e "$f" && ! -L "$f" ]] || { echo "Already exists: $f. Nothing overwritten.";exit 1; }
done
if [[ "$1" == --install ]];then
  source /etc/os-release
  [[ "$ID" == fedora ]] || { echo "Use --configs-only outside Fedora.";exit 1; }
  sudo dnf install quickshell kitty zsh fastfetch python3-dbus python3-tkinter python3-pillow python3-pyqt6 playerctl pulseaudio-utils bluez python3-gobject-base nm-connection-editor btop duf openssh-clients spectacle wl-clipboard iproute
fi
check
mkdir -p "$cfg" "$apps" "$(dirname "$link")" "$state" "$HOME/Wallpapers"
tmp=$(mktemp -d "$cfg/.kami-stage.XXXXXXXX")
placed=()
cleanup(){
  local result=$?
  if ((result!=0));then
    for f in "${placed[@]}";do rm -f -- "$f";done
    if [[ -f "$base/.kami-plasma2" && ! -d "$tmp/config" ]];then mv "$base" "$tmp/config";fi
  fi
  rm -rf -- "$tmp"
}
trap cleanup EXIT
cp -a "$src/config" "$tmp/config"
cp -a "$src/bin" "$tmp/config/bin"
chmod +x "$tmp/config/bin/"{kami,kami-kitty,study,packettracer,control}
touch "$tmp/config/.kami-plasma2"
mv -T "$tmp/config" "$base"
ln -s "$base/bin/kami" "$link";placed+=("$link")
for c in "${cmds[@]}";do
  f="$apps/kamikaze-plasma-$c.desktop"
  (set -C;printf '%s\n' '[Desktop Entry]' 'Type=Application' 'OnlyShowIn=KDE;' 'X-Kami-Owner=Plasma2' "Name=Kami ${c^}" 'Icon=preferences-desktop' "Exec=\"$base/bin/kami\" $c" >"$f")
  placed+=("$f")
done
echo 'Installed separately. From Plasma Wayland run ~/.local/bin/kami try'
