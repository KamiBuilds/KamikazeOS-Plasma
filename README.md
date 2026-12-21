# KamikazeOS / Plasma

**Fedora 45 · Wayland · plasma** &nbsp; / &nbsp; [Other edition](https://github.com/KamiBuilds/KamikazeOS-Hyperland) &nbsp; / &nbsp; [Proxmox, SSH & VPN](docs/CONNECTIONS.md) &nbsp; / &nbsp; [Wallpaper sources](#wallpapers)

Keep Plasma, KWin and your existing panel. Try a Quickshell bar above them for one session before enabling autostart.

![KamikazeOS top bar and dropdown](docs/preview.jpg)

*Interface preview with simulated data. The installer leaves your current display manager in place.*

## Start here

Use a normal user account in Plasma Wayland. Review the installer and DNF transaction before accepting. Keep this checkout for rollback.

Plasma 6 supplies KRunner, Dolphin and the KDE configuration tools. Run the doctor before starting the trial.

```bash
git clone --branch plasma https://github.com/KamiBuilds/KamikazeOS-Plasma.git
cd KamikazeOS-Plasma
bash install.sh --install
~/.local/bin/kami doctor
# Continue only if the checks pass
~/.local/bin/kami try
```

Run `~/.local/bin/kami walls` for the carousel. Kami saves the visibility of horizontal Plasma panels and sets them to auto-hide. Move to the edge to reveal Plasma. Use `kami panels` to restore visibility, `kami single` to re-enable auto-hide or `kami restart` after updates. Run `~/.local/bin/kami disable` to stop the trial. Use `~/.local/bin/kami enable` to start the bar on Plasma login.

## Updating an existing install

Run these commands from Plasma Wayland. The editor uses wl-copy for image clipboard support.

```bash
cd ~/KamikazeOS-Plasma
git pull --ff-only && bash update-desktop.sh
sudo dnf install wl-clipboard
~/.local/bin/kami restart
```

## Super shortcuts

**Super** is the Windows key, called **Meta** in KDE. These are suggested bindings. Assign the installed apps under **System Settings → Keyboard → Shortcuts**. Existing shortcuts stay untouched. Check for conflicts with Overview and Peek at Desktop.

| Suggested keys | Application | Action |
|---|---|---|
| Meta + Return | Kami Terminal | Open transparent Kitty |
| Meta + Shift + D | Kami Dashboard | Toggle the panel |
| Meta + Shift + W | Kami Walls | Browse wallpapers |
| Meta + Shift + F | Kami Files | Search your home directory |
| Meta + Shift + T | Kami Study | Open Packet Tracer and Firefox on desktop 5 |

KWin controls fullscreen and transitions. Use F11 in Firefox. Run `~/.local/bin/kami five` to create missing desktops up to five. Clicking a missing workspace also creates it. Use `~/.local/bin/kami screenshot` for a region or `~/.local/bin/kami screen` for the whole desktop. Both use Spectacle in the background. Bind the latter to Print in KDE Shortcuts if you want to replace the native Print action. A bare Meta key may already belong to the Plasma launcher. Reassign Meta to Kami Dashboard in Shortcuts if available, or use Meta+Shift+D. Lock wallpaper sync is opt-in with `~/.local/bin/kami match-lock on` and uses KDE’s Image lock plugin. Switch it off with `~/.local/bin/kami match-lock off`.

## What gets installed

| Component | What it does |
|---|---|
| Quickshell | Five workspace buttons and one dropdown for media, sound, Wi-Fi, Bluetooth, system meters, homelab, Proxmox and settings |
| Kitty + Zsh | Separate 72% opacity profile with DepartureMono Nerd Font Mono. Run `kamifetch` for shiny pixel Arcanine, or `kamistats` for meters |
| Fastfetch, btop and duf | CPU, memory, uptime, root disk and mounted filesystem usage |
| Playerctl and PulseAudio utilities | Playback and volume controls for compatible players and audio devices |
| NetworkManager and OpenSSH integration | Saved VPN profiles, optional Cisco client and guest SSH sessions |

Kitty uses **Ctrl + Shift + ↓ / ↑** for transparency. **Ctrl + Shift + Backspace** restores the preset and **Ctrl + Shift + 0** makes it opaque.

<details>
<summary>Exact packages requested by install.sh</summary>

```text
quickshell kitty zsh fastfetch python3-dbus python3-tkinter python3-pillow python3-pyqt6 playerctl pulseaudio-utils bluez python3-gobject-base nm-connection-editor btop duf openssh-clients spectacle wl-clipboard iproute
```

</details>

Use `bash install.sh --configs-only` if dependencies are already present. Install Firefox, Packet Tracer, Spotify and Cisco Secure Client separately for those integrations. GPU drivers stay unchanged. [Connect your lab](docs/CONNECTIONS.md) for verified HTTPS monitoring and optional per-guest power controls.

## Switching between Hyprland and KDE

Update both installations with `bash update-desktop.sh` in each checkout. Use the same Linux user. Enable the Plasma edition once with `~/.local/bin/kami enable` in Plasma Wayland. The next session picks up the last KamikazeOS carousel selection and palette, including imported images. Native wallpaper settings outside the carousel are independent. The shared selection lives in `~/.config/kamikaze-shared/wallpaper.json`. Plasma keeps its original wallpaper for `kami restore`.

**Login screen (optional, machine-wide).** After choosing an image, run `bash login-wallpaper.sh check`, then `bash login-wallpaper.sh enable` from either checkout as your regular user. This needs administrator approval once and publishes a JPEG of each selected picture for everyone who can see the machine, including before sign-in. Supports Plasma Login with the Image plugin and SDDM with the installed Kamikaze Afterglow theme. The helper updates the file on disk. A cached greeter may only refresh at the next boot. Run `bash login-wallpaper.sh disable` before uninstalling or changing the display manager. Never restart the display manager during a working session.

**Audio.** Click the speaker beside any output slider to toggle that device. The highlighted speaker without waves means muted. Volume is preserved.

## Spotify cassette

Open **Dashboard → Media**. Click the cassette, paste a full Spotify track link or a `spotify:track:` URI, press Enter and click the result to play it locally. Escape closes search. Playback uses playerctl and targets Spotify only. The tape title follows the actual player. By default, choosing a track starts an installed Spotify desktop app on demand (native or Flatpak). Sign in once first.

For playback elsewhere with the laptop client closed, select **Connect**, pick a Premium Spotify device, then click a track. The output resets to Laptop when you close search. Transport and volume stay local.

### Background playback and saved playlists

Run `bash cassette.sh enable` once from this checkout as your normal Fedora user. This installs Fedora runtime dependencies and downloads the official [Spotifyd 0.4.2](https://github.com/Spotifyd/spotifyd/releases/tag/v0.4.2) Linux default build. It checks the SHA-256 digest from GitHub and runs a version check before installing the executable and starting the shared user service. No Rust build is needed. If you prefer compiling, use `bash cassette.sh source` on a fresh install. Build output goes to `~/.config/kamikaze-spotify/build.log`. Spotifyd is an unofficial player requiring Premium. Its PulseAudio backend works with Fedora's PipeWire Pulse service. LAN discovery is disabled.

1. Open the Spotifyd sign-in URL in your browser and approve playback. Use the same Spotify account for the cassette. Spotifyd keeps its own credentials under `~/.config/kamikaze-spotify/auth`.
2. Approve access to private and collaborative playlists in the browser if asked. Existing cassette users can reuse their saved client ID. For a first connection see the Web API setup below. Repeat just this step with `python3 bin/spotify.py authorize-playlists`.
3. Open **Media → Playlists**. Saved and followed playlists load automatically. Use Next and Back to browse or type part of a name to filter all pages. Use Down and Enter to play a match. Click the tape for individual songs. Toggle **Shuffle** after playback starts.
4. Laptop playback now uses the background player. If it is unavailable the cassette reports an error and leaves the desktop app closed. Choosing Connect explicitly targets the selected device. Its shuffle indicator reflects the last setting sent during this selection.

Run `bash cassette.sh doctor` for service, player, playlist count and permission checks without account details. If playlists are missing, run `bash cassette.sh library` to grant library access with the same account as Spotifyd. Run `bash cassette.sh status` to check the service or `bash cassette.sh login` to repeat Spotifyd authorization. Run `bash cassette.sh disable` to stop autostart and restore desktop playback for both editions. This retains the local build and authorizations. Disable it separately when removing the last desktop. Only one setup is needed per Linux user. Both checkouts need the updated dashboard files.

### Enable title and artist search

1. Create a personal Web API application in the [Spotify developer dashboard](https://developer.spotify.com/dashboard). Spotify account eligibility and app limits apply.
2. Register exactly `http://127.0.0.1:8765/callback` as a redirect URI and save it.
3. After installation run `python3 ~/.config/kamikaze-plasma/bin/spotify.py connect`. Enter the **Client ID** only. Approve access in your browser within 150 seconds.
4. Type a song or artist in the cassette and press Enter. Choose one of up to five results. Search terms go to Spotify on submission.

Both desktops use the same local authorization. A normal update, login or session change requires no setup. Check with `python3 ~/.config/kamikaze-plasma/bin/spotify.py status` without launching a browser. The helper refreshes access automatically. Only use `authorize-devices` for an older search-only grant if Connect reports missing permissions. Spotify [requires renewed authorization after six months](https://developer.spotify.com/blog/2026-06-18-refresh-token-expiration) or if access is revoked. Run `connect` in that case to reuse the saved Client ID.

Proxmox uses the same saved API token in both desktops. Set it up once in **Proxmox → Setup → Test and save**. Keep the secret blank on later edits to reuse it for the same URL, token ID and CA. Changes to those fields require entering the secret. SSH and guest power confirmations stay separate.

[PKCE](https://developer.spotify.com/documentation/web-api/tutorials/code-pkce-flow) uses no client secret. Tokens are stored in plaintext in an owner-only file at `~/.config/kamikaze-spotify/session.json`. Keep it private. Run `python3 ~/.config/kamikaze-plasma/bin/spotify.py disconnect` to remove it and revoke the app in Spotify account settings. Uninstalling a desktop leaves the connection intact.

## Files and Packet Tracer

Files opens the themed search. Enter or double-click reveals the result in Dolphin. **Open file** uses your default application, except for Packet Tracer labs (.pkt, .pka, .pkz) which use the Cisco launcher. Your desktop MIME settings stay unchanged.

Study uses the same launcher and opens Firefox on desktop 5. Check detection with `~/.config/kamikaze-plasma/bin/packettracer --check`. The resolver checks PATH, common /opt locations and local installs. To override it, put one absolute executable path without quotes in `~/.config/kamikaze-plasma/packettracer.path`. Cisco Packet Tracer must already be installed.

[Connect Spotify and Proxmox step by step](docs/SETUP.md)

## Bluetooth devices

Open the Bluetooth tab, turn Bluetooth on and expand **Devices**. Discovery runs for 15 seconds. Choose **Pair** on a nearby device or **Connect** on a saved one. Compare codes on both devices before confirming. For a keyboard, type the displayed code on the keyboard itself and press Enter. Battery level appears when BlueZ reports it. Use **Disconnect** to keep a pairing, or **× → Forget** to remove it. Select the connected headphones under Audio outputs if needed.

Use Up and Down to move between controls and Enter to activate them. Closing the drawer stops its Bluetooth helper, including any pending pairing. The helper uses the first powered adapter. On an existing Fedora installation, install `python3-gobject-base` if `/usr/bin/python3 -c 'from gi.repository import Gio'` fails.

## Keyboard and Capture

Open the dashboard. Left and Right cycle through its tabs in visual order. Up and Down move the focus ring among available controls. Enter activates the focused control. On a slider, Left and Right adjust the value. Move off the slider to switch tabs. Escape closes the panel. The cassette search field keeps normal text editing.

The cloud tab draws a weather scene from the current conditions with a night palette, moving clouds, rain, fog, snow and a cold indicator. Animation pauses while hidden.

In Capture, choose Full screen, Region or Active window, set a delay of 0–30 seconds and choose New capture. Use Pen, Arrow, Box, Redact or Crop. Redact paints a solid rectangle. Save a flattened PNG with Ctrl+S or choose a new path with Ctrl+Shift+S. Ctrl+C copies the image, Ctrl+Enter does both and Ctrl+Shift+Z redoes the last edit.

## Desktop and homelab update

From the repository folder run `bash update-desktop.sh` after pulling changes on an existing installation. This backs up affected files, replaces the managed shell components, helpers and private Zsh profile, and removes the retired service from your local list. Log out and back in afterwards. The top bar keeps the time. The desktop clock and note overlays are gone.

Open the cloud icon for [Open-Meteo](https://open-meteo.com/) weather. The forecast defaults to Den Haag and refreshes on opening and every 15 minutes while visible. Run `python3 ~/.config/kamikaze-plasma/bin/weather.py "Rotterdam"` to save the first matching city locally, then click Refresh. City search sends the name to Open-Meteo and forecasts send coordinates. No GPS lookup.

Drag an image from Firefox or a local folder onto the top bar to save it to your system Pictures folder (usually `~/Pictures`). The original bytes are preserved and duplicate names get a number. The confirmation disappears after two seconds. The wallpaper carousel stays separate. If a site only provides a post link, open the image in its own tab and drag it from there. Remote images require direct public HTTPS access. Limit 32 MiB and 40 megapixels.

Open **Homelab → Edit servers**. Enter each full HTTP or HTTPS address, enable its checkbox and save. Use trusted LAN or VPN addresses without credentials. Checks run on opening Homelab, every 30 seconds while visible and on Refresh. Up means 2xx. Redirects and login challenges get their own labels. Down indicates 5xx or connection failure from this laptop. TLS and other client errors are shown separately. Requests use HEAD with GET fallback for 405 and 501, without following redirects. No private addresses ship in the repository.

For the shiny Arcanine sprite use [pokemon-colorscripts](https://gitlab.com/phoneybadger/pokemon-colorscripts) on PATH. If missing, run `bash arcanine.sh` after install. The updater does this automatically. It fetches the artwork from GitLab once, without executing upstream scripts. If unavailable, Fastfetch shows text until the sprite is installed.

## Wallpapers

Both editions scan **~/Wallpapers** and an existing readable **/Wallpapers**. Drop JPG, PNG or WebP files directly into the folder and reopen the carousel. Keep your originals there when upgrading. Each edition has its own selected wallpaper and palette. Midnight is the fallback.

All eleven wallpapers come with matching palettes. Click a thumbnail to open the bundled image. The first five titles link to the original source pages.

| Preview | Preset | Accent | Resolution |
|---|---|---|---|
| [<img src="config/wallpapers/kafka.jpg" width="164" alt="kafka">](config/wallpapers/kafka.jpg) | [Kafka · Neon Rain](https://4kwallpapers.com/anime/kafka-honkai-star-19495.html) | `#e6a3d8` | 2048 × 1152 |
| [<img src="config/wallpapers/makima.jpg" width="164" alt="makima">](config/wallpapers/makima.jpg) | [Makima · Porcelain](https://www.pixiewall.com/wallpaper/chainsaw-man-makima-gesture-finger-gun-pointing-7819) | `#a0243d` | 2048 × 1152 |
| [<img src="config/wallpapers/2b.jpg" width="164" alt="2b">](config/wallpapers/2b.jpg) | [2B · Lunar Eclipse](https://hdqwalls.com/wallpaper/3840x2160/2b-nier-automata-2026) | `#c7d2e7` | 3840 × 2160 |
| [<img src="config/wallpapers/melancholia.jpg" width="164" alt="melancholia">](config/wallpapers/melancholia.jpg) | [Melancholia · Rain](https://backiee.com/wallpaper/anime/269208) | `#a1bccd` | 1920 × 1080 |
| [<img src="config/wallpapers/yoru.jpg" width="164" alt="yoru">](config/wallpapers/yoru.jpg) | [Yoru · Crimson War](https://www.pixiewall.com/wallpaper/yoru-chainsaw-man-war-devil-4k-15597) | `#fc6676` | 2048 × 1152 |
| [<img src="config/wallpapers/castle.jpg" width="164" alt="castle">](config/wallpapers/castle.jpg) | Castle · Moss Valley | `#c2ce95` | 1920 × 1080 |
| [<img src="config/wallpapers/alley.jpg" width="164" alt="alley">](config/wallpapers/alley.jpg) | Alley · After the Rain | `#ffb1ab` | 2048 × 1152 |
| [<img src="config/wallpapers/byakko.jpg" width="164" alt="byakko">](config/wallpapers/byakko.jpg) | Byakko · White Tiger | `#ffca99` | 2048 × 1152 |
| [<img src="config/wallpapers/frieren.jpg" width="164" alt="Frieren">](config/wallpapers/frieren.jpg) | [Frieren · Midnight Bloom](https://www.pixiewall.com/wallpaper/sousou-no-frieren-stars-night-4k-34365) | `#88b4ff` | 2048 × 1152 |
| [<img src="config/wallpapers/cobalt.jpg" width="164" alt="Golden sunglasses on cobalt blue">](config/wallpapers/cobalt.jpg) | Cobalt · Golden Hour | `#ffca21` | 2048 × 1152 |
| [<img src="config/wallpapers/reze.jpg" width="164" alt="Reze">](config/wallpapers/reze.jpg) | [Reze · Poison Garden](https://4kwallpapers.com/anime/chainsaw-man-the-22996.html) | `#d2a6ff` | 2048 × 1152 |

See [source links](config/wallpapers/sources.json), [palettes](config/themes.json) and the [font license](config/kitty/fonts/LICENSE). Artwork belongs to its respective creators.

## Restore from Plasma

Save work and reconnect your displays. Run `~/.local/bin/kami restore` to revert managed wallpaper, lock and virtual desktop changes. KWin may move windows. Run `bash install.sh --uninstall` to restore and archive the profile under `~/.local/state/kamikaze-plasma`. Remove any keyboard bindings you added manually.

Both removal paths retain packages, personal images and shared connection settings. Revoke unused Proxmox tokens on the server.

## Development

Edit [the shell](config/shell/shell.qml), [the terminal](config/kitty/kitty.conf) or [the helpers](bin/). The following tests use simulated services and isolated installs. Check actual hardware, compositor effects and live VPN or Proxmox connections on your own system.

```bash
python3 -B -m unittest discover -s tests
bash tests/install.sh
```
