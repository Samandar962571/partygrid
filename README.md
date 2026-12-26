# PartyGrid V10 🎮

32 original multiplayer party games for phones, PCs and shared TVs. Play online private rooms through a hosted WebSocket service, or direct browser-to-browser Local Play using WebRTC on the same Wi-Fi. Optional standalone LAN host is retained.

## Play
- **Online:** open the hosted PartyGrid URL, choose Online Private Rooms, create or join a room.
- **Local browser beta:** choose Local Wi-Fi Play. A modern browser automatically loads the Python game engine in a worker; friends join the local room code/QR over a direct WebRTC connection. Initial pairing needs internet, no manual Python or app installation, and the host tab stays open. Existing matches can continue if signaling goes offline. Guest-network isolation or browsers that cannot establish a direct connection may require Online Play.
- **Shared screen:** select Shared screen before creating a room. Phones as controllers, private card hands and Bingo grids stay private. On an older TV use the legacy `/tv` online or LAN page; the browser-local engine needs a modern browser.

## Run locally / deploy
No third-party Python dependency is needed for standard local LAN play: Python 3.10+, extract/clone, run `python server.py` or `START-WINDOWS.bat`. All devices must use the same trusted network and the printed private IPv4 address.

For online services:
```sh
python -m pip install -r requirements.txt
python online_server.py
```
Or Docker: `docker build -t partygrid .` and `docker run --rm -p 8765:8765 partygrid`. The Docker build generates the browser engine and web bundles from source. Render Free is supported as a hobby host; link the GitHub main branch, Docker runtime, Free plan, region near players, health path `/health`.

## V10 highlights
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

## One-command LAN installers
Host on your own Windows PC or Android (Termux), with automatic Git/Python setup and a permanent `partygrid` start/stop command. [See installation guide and copy-paste commands](installers/README.md). Online private rooms and browser Local Play remain unchanged.
