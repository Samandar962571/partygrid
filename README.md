# PartyGrid V14 🎮

PartyGrid is a free, open-source collection of 32 original multiplayer browser games for friends on phones, PCs and shared TVs. Play online private rooms through a hosted WebSocket service, or direct browser-to-browser Local Play using WebRTC on the same Wi-Fi. Optional standalone LAN host is retained.

<!-- partygrid-readme-top:start -->
[![PartyGrid CI](https://github.com/Samandar962571/partygrid/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/Samandar962571/partygrid/actions) · **MIT licensed** · **32 games**

### [▶ Play PartyGrid now](https://partygrid.onrender.com/)

No download or account setup is required to play in the browser. Create a private room, share its code or QR, choose a game, and invite friends. [Check the hosted service](https://partygrid.onrender.com/health).
<!-- partygrid-readme-top:end -->

## Play
- **Online:** open the hosted PartyGrid URL, choose Online Private Rooms, create or join a room.
- **Local browser beta:** choose Local Wi-Fi Play. A modern browser automatically loads the Python game engine in a worker; friends join the local room code/QR over a direct WebRTC connection. Initial pairing needs internet, no manual Python or app installation, and the host tab stays open. Existing matches can continue if signaling goes offline. Guest-network isolation or browsers that cannot establish a direct connection may require Online Play.
- **Shared screen:** select Shared screen before creating a room. Phones as controllers, private card hands and Bingo grids stay private. On an older TV use the [TV host compatibility page](https://partygrid.onrender.com/tv) online or the legacy `/tv` LAN page; the browser-local engine needs a modern browser.

<!-- partygrid-installers-v2:start -->
## Quick install — host your own LAN server

The website is the easiest way to play; installation is optional. If you want to host the game server on your own phone or PC and play on the same trusted Wi-Fi, use these one-time installers. They download PartyGrid from GitHub, install missing Git/Python tools, and create the permanent `partygrid` command. After setup, local hosting works without internet.

### Windows 10/11 (CMD)

Open **Command Prompt** and paste this single command (requires PowerShell and WinGet/Microsoft App Installer if dependencies are missing):

```bat
curl.exe -fsSL https://raw.githubusercontent.com/Samandar962571/partygrid/main/installers/install-windows.ps1 -o "%TEMP%\partygrid-setup.ps1" && powershell.exe -NoProfile -ExecutionPolicy Bypass -File "%TEMP%\partygrid-setup.ps1"
```

When setup completes, open a new CMD. If a normal installation or firewall prompt appears, follow it and allow the game server only on your trusted **Private** network. The execution-policy option applies to this process only; the installer does not change the system policy.

### Android (Termux)

Install [official Termux](https://f-droid.org/packages/com.termux/) once, open it, and paste this single command:

```sh
pkg install -y curl && curl -fsSL https://raw.githubusercontent.com/Samandar962571/partygrid/main/installers/install-termux.sh -o "$TMPDIR/partygrid-setup.sh" && bash "$TMPDIR/partygrid-setup.sh"
```

Open a new Termux session after setup. No root or GitHub sign-in is needed to install this public project. Keep Termux running and the hosting phone awake during play.

### Daily commands (both platforms)

| Command | What it does |
| --- | --- |
| `partygrid` | Start the server; run again to stop it |
| `partygrid start` | Start explicitly |
| `partygrid stop` | Stop explicitly |
| `partygrid status` | Check server status and local addresses |
| `partygrid update` | Fetch the newest code (stop the server first; internet needed) |
| `partygrid logs` | Show server log output for troubleshooting |

On the hosting device, open [http://localhost:8765](http://localhost:8765/). Other players on the same Wi-Fi open the printed LAN address (for example, `http://192.168.1.7:8765`; use your device's actual IP), join a room, or scan the QR. For older TVs, append `/tv` to the host URL. Never use `localhost` on a different device.

You only install once per device. No need to keep the setup files or rerun the installer before each game. Do not expose port 8765 directly to the public internet.

[Full installer guide and source files](installers/README.md). The shared launcher was tested against V12 on Linux; physical Windows and Android install testing is still pending.

## Which play mode should I use?

| Mode | Best for | Internet |
| --- | --- | --- |
| Online Private Rooms | Friends playing from different locations | Required |
| Browser Local Wi-Fi Play (WebRTC beta) | Same-Wi-Fi friends with modern browsers and no manual server setup | Required for initial pairing |
| Standalone LAN hosting | Same-Wi-Fi players using a local PC or phone server | Required for installation/update only |

Shared-screen mode lets everyone watch the same PC/TV display while using their phones as controllers; individual mode shows the game on each device. Select the mode before creating a room. The older TV page supports online or standalone LAN hosting; browser-local WebRTC needs a modern browser.

## Game library — 32 original games

- **Arcade and action:** Bomb Tag, Color Clash, Stickman Party, Gravity Race, Stickman Clash, Turbo Tag, Light Trails, Gem Dash, Prop Hunt, Freeze Tag, Delivery Dash, Pulse Tap, Cosmic Bumpers.
- **Racing and sports:** Neon Circuit Racing, Mini Golf Battle, 8 Ball Pool, Soccer Shuffle, Air Hockey, Slime Volleyball.
- **Party, creative and puzzle:** Chaos Kitchen, Mystery Manor, Draw & Decode, Musical Tiles, Memory Duel, Trivia Showdown, Minesweeper Race, Pictionary Relay, Sky Stack.
- **Cards and board:** Chess Club, Color Cards, Bingo 25, Ludo Lane.

Game rules, arenas, team and tournament options depend on the selected game.
<!-- partygrid-installers-v2:end -->

## Run locally / deploy
No third-party Python dependency is needed for standard local LAN play: Python 3.10+, extract/clone, run `python server.py` or `START-WINDOWS.bat`. All devices must use the same trusted network and the printed private IPv4 address.

For online services:
```sh
python -m pip install -r requirements.txt
python online_server.py
```
Or Docker: `docker build -t partygrid .` and `docker run --rm -p 8765:8765 partygrid`. The Docker build generates the browser engine and web bundles from source. Render Free is supported as a hobby host; link the GitHub main branch, Docker runtime, Free plan, region near players, health path `/health`.

## V14 visual rebuild
- All 32 games have distinct reference-driven default renderers, original artwork, large readable HUDs, and an optional V13 Classic art style. See [V14 visual release notes](docs/V14_VISUAL_RELEASE.md).
- V13 game rules, all transport modes, shared controllers and mobile safeguards are preserved. The Draw & Decode paper is framed and correctly maps touch inputs.

## V13 game upgrade
- Game-specific mechanics, maps, feedback and optional rules, based on the Master Upgrade Book. See [V13 release notes](docs/V13_RELEASE.md) for implemented and deferred proposals.
- Keeps online private rooms, direct browser Local Play, standalone LAN, original controls and the V12.1 mobile viewport hotfix.

## V12.1 highlights
- Optional neon menu theme, lightweight round-start banner and short, motion-aware result confetti. Disabled on lower quality for live play performance.

## V12 highlights
- Mobile-first fullscreen landscape gameplay: edge-to-edge Fill or original-aspect Fit, safe-area handling, contextual on-board taps, drag-to-hockey, and touch overlays only for games that use them.
- Coalesced inputs, throttled DOM updates, adaptive Canvas resolution and frame pacing, visual interpolation, and optional WebSocket delta frames with resynchronization.
- Updated mechanics across the game library, stronger privacy and room reliability, plus expanded board-game rules. See [V12 release notes](docs/V12_RELEASE.md) for implemented features and remaining work.

## V10 foundation
- Package-organized game engine and automatic plugin discovery. The exact same pure rules power online, LAN and browser-local games.
- Standards-based Python dependencies, npm development tooling, reproducible browser archive and asset builds, GitHub Actions CI.
- Modern and ES5 TV renderer bundles; one WebP atlas for 32 preview cards, individually cached tutorial art, versioned static-only PWA cache. Room traffic, authentication, URLs containing room tokens and API data are never cached.
- Host room lock, player/spectator mute and removal, audience quick reactions, optional 20-second AFK assistance for chess/pool; other turn-based games retain their own timeout rules.
- General, Tech, Desi/Hinglish, Anime-inspired and private custom JSON packs for Trivia, Draw, Pictionary Relay and Mystery Manor.
- Browser-local anonymous device ID, win/loss/draw statistics, recent room resume within the server's grace window, SFX countdown cues and legacy TV audio toggle when supported.
- Optional SQLite room checkpoints, including room identity/settings and completed tournament points. Interrupted active rounds recover to the lobby; exact moving physics and live peer connections are not recovered.

## Repository structure
```
src/partygrid/
  engine.py           # pure authoritative room API and simulation
  registry.py         # discover game plugins
  games/              # grouped game-rule modules with shared helpers
  room_features.py    # room configuration, chat, bots
  content_packs.py    # validated private content
  browser_bridge.py   # pure engine wrapper for WebAssembly host
  runtime.py          # server loop and lock
  storage.py          # optional single-process SQLite checkpoints
  lan_server.py       # standard-library HTTP transport
  online_server.py    # async HTTP/WebSocket and peer signaling
web/
  games/modern/       # renderer source
  games/legacy/       # ES5-compatible renderer source
  bundles/            # generated bundles
  assets/             # generated thumbnail atlas and CSS
  local_p2p.js / local_worker.js
tests/                # rule, protocol, native-render and asset tests
scripts/              # reproducible asset builder
.github/workflows/     # CI
```
See [architecture](docs/ARCHITECTURE.md), [online setup](docs/HOST_ONLINE.md), [content packs](docs/CONTENT_PACKS.md), and [tests](tests/README.md).

## Development
```sh
python -m pip install -e '.[online,dev]'
npm ci
python build_browser_engine.py
python scripts/build_assets.py
npm run check:js
python -m pytest -q
```
The CI workflow runs on pushes and pull requests. Newly added game modules export MODES/start/tick/action and optional public/timeout/bot_step. Add an original renderer in web/games and register its ID with `PartyGridRegister`; rebuild the bundles. Existing related games are grouped to avoid duplicate physics code.

## Limitations
Online simulation is one authoritative process. Optional checkpointing is **not** horizontal scaling or hot recovery: set `PARTYGRID_DB_PATH` to a private writable persistent file path to opt in. Render Free storage can disappear on restart, so durable recovery requires a persistent volume or future external store. Free compute, idle sleep and internet latency still apply. No cross-device account/cloud profile sync; local browser stats are per device. Physical mobile/TV touch, FPS, and same-Wi-Fi Chromium/Android connections need real-device playtests. Loopback network and native Canvas checks do not prove hardware performance.

Original game visuals and rules. MIT license; preserve QR-LICENSE.txt for the bundled QR implementation. No branded game assets.

## Contributing and feedback

Found a bug, slow TV performance, or a controller problem? [Open an issue](https://github.com/Samandar962571/partygrid/issues) with the game name, device/browser, play mode, steps to reproduce, and any FPS or latency readings. Pull requests for bug fixes, accessibility, performance, new original games and translations are welcome; run the development checks before submitting.

PartyGrid is a hobby open-source project released under the [MIT License](LICENSE). Keep the QR implementation notice in [QR-LICENSE.txt](QR-LICENSE.txt).
