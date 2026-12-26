# PartyGrid V8 — Arena & Tabletop Expansion

**32 original games** (27 existing + 5 new). Local PC/phone/TV private rooms, with a dedicated low-spec TV interface. This package is a runnable hobby project, not a deployed public service.

## Quick start
1. Close the old server with Ctrl+C. Extract this V8 ZIP into a new folder; run `START-WINDOWS.bat` (Python 3.10+).
2. PC/phone: open the printed LAN URL (e.g. http://192.168.1.7:8765). TV: append **/tv**. All devices must use the same Wi-Fi for LAN; never use localhost on a different device.
3. TV: select Auto quality first; if lag persists, choose Potato. Press START TV ROOM and scan the QR on phones. The displayed FPS and request round-trip time help distinguish slow graphics from network delay. All 32 modes have TV renderers; older physical TV performance must still be checked.
4. PC host: choose Individual or Shared screen. Phones in shared mode have controllers only. Use fullscreen button and landscape if supported.
5. Want internet play? See HOST_ONLINE.md. The Dockerfile includes all V8 modules; a Render/GitHub account and deployment are still needed.

## V8 expansion
- **Color Cards:** match colors and numbers, draw, skip, reverse, +2, wild; no branded assets. Each player sees only their own hand. TV shows public discard and card counts; shared phones show a private playable hand.
- **Bingo 25:** each player gets a randomized 5×5 grid of 1–25; call a number on your turn, marks apply to all boards, first five complete lines. The TV shows public called numbers and line counts, not secret boards.
- **Ludo Lane:** 2–4 players, roll a six to enter, safe star spaces, capture and exact arrival at home. TV board with direct phone roll/pawn buttons.
- **Cosmic Bumpers:** 2–8 colorful toy rollers paint tiles, collect boosts, bump and tag; three arenas, teams supported. Pure cartoon paint-tag play.
- **Sky Stack:** 2–8 synchronized block queues, rotate, move and drop. Unbalanced tower groups wobble and tumble using cartoon support rules. Four themes, teams and bots supported. Left/right joystick or arrows move; up/Action rotates; down soft-drops; DROP or Shift fast-drops.
- **Bomb Tag:** 7 total distinct arenas: Crystal Cavern (classic), Moon Garden (low gravity), Jungle Bounce (spring pads), Neon Metro (lifts + boosts), Frost Factory (slippery traction), Sky Islands (floating lifts and spring pads), Candy Rush (spring and staggered platforms). Random selects an arena at the start. Rotation chooses a different arena after each elimination, preserving scores. Optional collectible speed boosts, dash recharge and spring pickup. The 40–60 second random countdown does NOT reset on tag transfer. Near the countdown end the current token holder gets a small catch-up speed boost.
- More selectable map variants for Mini Golf, Color Clash, Chaos Kitchen, Gravity Race, Stickman Clash, Light Trails and Gem Dash, in addition to the existing racing, bumper, soccer and volleyball maps. Choose in room Game Rules; on dedicated TV use the Arena/Map selector before PLAY.
- TV Auto/Potato modes retained. Modern Bomb Tag caches static sky and stationary ledges on a resolution-sized offscreen canvas; TV still uses simplified Canvas. Static tabletop frames and TV polling are throttled when possible. Performance depends on real device and Wi-Fi; actual hardware FPS not tested.
- All five new games support local practice bots. Shared phone controls are intentionally controller-only except private cards / Bingo numbers.
- V8 verification: python test_v8.py, test_v8_table.py, test_v8_stack.py, test_v8_bump.py; all 32 startup and HTTP/controller tests. Native Canvas render smoke tests: python generate_test_states.py then node test_main_v7.js and test_render_v7.js (the file names are retained). Their environment uses @napi-rs/canvas only for tests. All assets are original in-code visuals; no external asset download required.

## What's in V7
- Ten added games: Prop Hunt, Freeze Tag, Delivery Dash, Musical Tiles, Memory Duel, Trivia Showdown, Minesweeper Race, Pictionary Relay, Pulse Tap and Slime Volleyball.
- TV Auto/Potato/Low/High modes, smaller backing canvas, reduced decorations on Potato, adaptive timing, fewer DOM writes, FPS/latency reporting. Modern home settings include Auto/Potato/Low/Medium/High and gamepad support where the browser exposes Gamepad API, sensitivity, left-handed controls, high contrast, SFX/music sliders, optional vibration.
- Map/rule variations for Bomb Tag, Racing, Turbo Tag, Soccer and Slime Volleyball; Bomb Tag retains random 40–60 seconds every elimination. Configurable round durations for selected older games, race lap/goal targets and optional power-ups in supported sports games.
- Free play, teams, 3/5/7/10-match tournament/Marathon, random game choice, voting, optional ready gate, shuffled teams, MVP and match statistics. Room passwords, spectators, chat/reactions, host transfer (individual rooms), lobby moderation; reconnect by refreshing the same tab within approximately three minutes, as long as the server and room survive.
- Practice bots in supported movement and memory games with adjustable decision speed; not all precision/secret-role games support bots. Favorites, recently played, local recent player names, how-to-play cards, local daily/weekly goals, win-based profile badges and final five-second local replay (PC/individual views, not physical-TV legacy page). Install prompt when supported on HTTPS/localhost; no offline multiplayer.
- All stats, unlocks and recent names are browser-local; no account or cloud synchronization. Hinglish option changes a few labels, not a full game translation. Pulse Tap uses a visual timing challenge; optional original ambient loop is not a licensed soundtrack. Browser audio needs a user gesture. No real-time friends backend, true animated preview videos or automatic online deployment. Rooms reset on server stop.

## Shared TV/PC screen: real controllers
1. On the large display, choose **Shared screen** and create a private room.
2. Players scan the QR. The QR opens a dedicated controller join screen with the code prefilled. Choose a nickname/avatar and press Connect controller.
3. Phones show a **Controller connected / READY** screen. Host picks a game on the large display.
4. During the game **only the TV/PC draws the game board**. The phones show only controls, private player information if needed, and status.
   - Movement games have analog joystick and game-dependent action button (Dash, Boost, Kick, etc.).
   - Chess, 8 Ball Pool and Mini Golf use a **blank touchpad**. Move your finger to position the colored cursor visible on the TV; press Select square (chess) or Shoot / confirm (pool and golf). For chess, select the piece and then select the destination using the same button. For golf/pool, aim relative to your ball on TV.
   - Drawing artist sees a private word, pen palette, and a blank drawing touchpad. Ink appears on TV, not on the phone. Other players see only guess input.
   - Mystery Manor shows a private role and voting buttons; memory game players watch the TV sequence and respond using color buttons.
5. Host ends the round or opens next tournament match. Phone controls stay controller-only. If the host disconnects, the controller stays a controller rather than becoming a game board.
6. If you want, press the fullscreen button on the TV and **Fullscreen controller** on each phone.

## Individual screen mode
Choose Individual screens; every registered player gets their own game view and controls. Landscape is recommended on mobile. On supported mobile browsers, pressing Join/Create also requests native fullscreen and landscape. Tap the **⛶** button if fullscreen did not open. Android browsers may permit landscape rotation lock; if not, manually rotate. Landscape touch controls overlay the sides of the main board instead of reserving wide columns. The game fills the browser viewport even without native fullscreen, reserving control space at the sides and scaling the board to the remaining available area. Portrait uses a bottom control row. No browser-independent app installation required.

## Performance changes
- Removed the projection renderer; original lightweight 2D vector arenas remain.
- Server simulation targets 30 updates per second; 55 ms input sampling plus latest-state queue and ordered movement packets.
- Movement and sports objects interpolated on clients; drawing uses batches. Static chess/draw boards only repaint when their state changes.
- Shared controller payloads omit board geometry, chess positions and drawing lines, reducing traffic and local rendering.
- HTTP compression, persistent HTTP connections, and health check for remote hosting. Actual performance depends on browser/device/Wi-Fi/host quality. Native fullscreen, QR camera scan, and physical phone/TV FPS require live device verification.

## Original match formats and games
The original 17 games and formats as V3/V4: free play, balanced team competition in eligible games (even number of players), and tournaments of 3/5/7 rounds with tiebreakers. Two-player games are limited to two registered players.

Original eight: platformer Bomb Tag, Color Clash, Chaos Kitchen, Mini Golf Battle, Stickman Party, Mystery Manor (3+), Draw & Decode, Gravity Race.

Others: Neon Circuit Racing, 8 Ball Pool (simplified rules: fixed solid/stripe groups, no formal ball-in-hand), Stickman Clash (non-graphic bump game), Chess Club (legal moves with automatic queen promotion), Turbo Tag (fictional bumper-car tag), Soccer Shuffle, Air Hockey, Light Trails, Gem Dash.

Desktop: WASD/arrows to move, Space for special action. In platform Bomb Tag and Stickman Party's platform sprint, Space or Up jumps (twice before landing), Shift dashes, Down drops through one-way ledges. Mobile: joystick/action. Tap-based games use the board on individual screens or the TV cursor touchpad in shared mode.

## V6 gameplay additions
- **Bomb Tag:** Original side-view moonlit arena with cartoon runners, one-way ledges, moving platform, jump/double jump, drop-through, acceleration and dash. Every elimination phase gets a random 40–60 second countdown. Transfer does not restart the clock; last player standing wins.
- **Stickman Party:** First stage is a side-view platform sprint with checkpoints and fall recovery, then the previously implemented disappearing tiles and memory stages.
- **Game over:** Host can Restart, Return to lobby, or Play another game (opens the game picker). Tournament restart explicitly restarts the tournament; Next Match is available for progression.
- **Neon racing/Turbo Tag/Soccer:** responsive steering and boost pads, bumper-tag grace, input-buffered kicks, score feedback and arcade particles.
- **Stickman Clash, Light Trails, Gem Dash:** charge stars, trail hop, mirrored maze variants, timed jackpot crystals and polished effects.
- **Pool, Chess, Air Hockey:** cursor-guided aim/power feedback, chess hover/legal move clarity, goal celebration and puck trails.
- **Mini Golf/Kitchen/Mystery/Draw/Gravity:** aim guide, order streaks, private verified-safe clues, artist rotation and arena visuals. The room's rules and shared-screen privacy remain unchanged.

## Internet play
See HOST_ONLINE.md. Dockerfile, render.yaml and /health are retained for free hobby hosting. A hosted HTTPS server is necessary for cross-network internet play and the PC can be off. LAN remains the default. No hosted server deployed in this package.

## Test and verification
- `python test_v6.py`: platform controller and random timer via HTTP, actual game-over/restart/another game.
- `python test_platformer.py`: double jump, dash, timer transfer, range and repeat random phases, complete playable sprint.
- `python test_v5.py`: real server requests for shared/controller-only state, cursor targeting, two-step Chess e2-e4, pool/golf shots, drawing, ordered movement, host disconnect.
- `python test_v3.py`: all shared modes, QR, privacy, teams, tournament scoring.
- `python test_http.py`, `python test_smoke.py`, `python test_extra_drive.py`, `python test_table.py`, `python test_extra_party.py`: game and connection logic. 
- The original 17 modes were tested through the simulated UI role transitions (the actual app hides the game canvas from every shared controller). Viewport fit math checked for several portrait and landscape sizes. A physical mobile browser playtest is still necessary to confirm native fullscreen behavior and performance.
- Original programmatic artwork and MIT QR encoder. QR-LICENSE.txt includes the upstream notice.

## V6.1 Smart TV compatibility
If a Smart TV browser shows the home layout but the avatars, catalog and mode selection do not work, the browser is likely unable to execute the main modern JavaScript. On the TV open **http://YOUR-PC-IP:8765/tv** rather than the root page, and select **START TV ROOM**. This dedicated ES5/Canvas host uses an older-browser-friendly interface and simplified 2D visuals. Scan its QR using modern phone browsers as usual; the same V6 gameplay rules work. It supports selecting games, team/tournament formats, restart and return to lobby. The regular root page on phones and PCs is unchanged except for the clearer shared-screen button. Physical TV-browser compatibility still needs testing; if JavaScript or basic Canvas is unsupported, connect or cast a laptop browser to the TV.

## V7 verification
Run python test_v7.py, test_v7_party.py, test_v7_table.py, test_v7_sports.py, test_v3.py, test_v5.py, test_v6.py and test_tv.py. Native Canvas simulated rendering tests: python generate_test_states.py then node test_render_v7.js / node test_main_v7.js (requires @napi-rs/canvas in test environment only). Actual phone and TV hardware were not available.
