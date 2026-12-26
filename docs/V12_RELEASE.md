# PartyGrid V12 / V12.1 — mobile-first game night

This release was developed from the owner's two upgrade documents. It retains all 32 original games, hosted online rooms, direct browser-local WebRTC, standalone LAN installers, phone controllers, and the ES5 TV page. It prioritizes reliable multiplayer, meaningful mechanics and genuinely usable phone controls over expensive visual effects.

## V12.1 optional presentation polish
- The supplied enhanced V10 build offered an arcade theme, intro and celebration effects. V12.1 adds lighter, independently implemented versions: neon menus, brief round-start banners, and 12–22 result-only confetti particles, disabled by low/potato graphics, reduced motion or the user setting. V12 backend protections remain authoritative; no V10 code was restored.

## Phone layout & input

- Full-viewport gameplay, safe-area and visual viewport updates, mobile landscape Fill (no crop) and original-aspect Fit preference. The legacy CSS letterboxing rule is explicitly overridden; canvas bitmap fills its measured box.
- Compact HUD, native fullscreen on a user gesture when supported, a fallback prompt and installable PWA. Browser security rules can require a second tap from guests; an unsupported browser cannot be forced into fullscreen.
- Overlay gamepad for movement games; touch the board for Bingo, Ludo, Cards, Trivia, chess, Memory and drawing. Drag the Air Hockey paddle on an individual phone, long-press Minesweeper cells to flag, and tap the visual beat directly in Pulse Tap. Shared controllers still get the relevant private buttons/touchpad. Keyboard/gamepad access retained.
- Touch inputs are coalesced, rate limited and released on cancel/blur. DOM updates are batched; Canvas frame pacing/quality adapts automatically, interpolates visual player and ball positions, skips unchanged board frames and caps replay snapshots. Server remains authoritative.
- In-game Fit/Fill, graphics, sensitivity, left-handed, high-contrast, vibration, volume and reduce-motion preferences. Game info and moderation remain available without consuming the mobile arena.

## Multiplayer and reliability

- Per-room exception isolation; a failing room recovers to lobby or is safely dropped rather than terminating the tick loop. Aggregate-only error/tick metrics and sanitized logs.
- Failed join and room creation throttles, per-source active-room caps and idle lobby cleanup; LAN and online entry points covered. The server does not blindly trust forwarded client-IP headers. Configuring a custom reverse proxy is documented in source.
- Shared viewer projection across online, LAN and browser-local paths, with private card hands, clues, drawing words, answers, roles and hiding positions filtered as appropriate.
- Negotiated WebSocket delta protocol including revision checks, full fallback and resync; legacy clients and polling remain compatible. A simulated 20-frame Tag sample used about 36% fewer uncompressed JSON bytes. This is not a guaranteed latency or bandwidth reduction on every network.
- Late join queue keeps a newcomer as a spectator until an eligible next match or lobby, with the same token and eight-player cap.
- Party Night: five voted games, three server-selected compatible candidates between matches, placement scoreboard, double-point fifth match. Round awards use recorded score statistics. Public, download/shareable scorecard contains no invite credentials.

## All 32 games — selected improvements

| Game | New or enhanced features |
| --- | --- |
| Bomb Tag | Shield blocks one transfer, frost pickup, vertical lifts, visual urgency; random 40–60s token timer retained, no reset when tagged |
| Color Clash | Speed/brush pickups, territory progress |
| Chaos Kitchen | Timed orders, cooking, expiry, combo feedback |
| Mini Golf Battle | Aiming/power feedback, swept ball collision and bounce prediction |
| Stickman Party | Stage titles/intros and warning tiles before they fall |
| Mystery Manor | Observer/role privacy and real voting deadline/progress |
| Draw & Decode | Private word choices, contiguous-stroke undo, public hints |
| Gravity Race | Checkpoints, speed pads, recovery to checkpoint |
| Stickman Clash | Dodge and separate cooldown |
| Light Trails | Shield, boost pickups, shrinking arena |
| Gem Dash | Timed gem-collection combo |
| Color Cards | Optional multiple hands, playable card emphasis, turn timer, private teammate card-assist |
| Bingo 25 | Five win patterns, last calls and pattern progress |
| Ludo Lane | Two-pawn quick mode, team partnerships, legal moves, dice/move feedback |
| Neon Circuit Racing | Drift boost, lap-times, trails and minimap |
| Turbo Tag | Warp gates, short cartoon tag slow and comeback cooldown |
| Soccer Shuffle | Assisted passes, charged kick feedback and Golden Goal |
| Prop Hunt | Themed rooms, limited swaps, private decoys, end-round reveals |
| Freeze Tag | Ice momentum, rescue progress and temporary shield |
| Delivery Dash | Urgent/fragile parcel bonus, destination arrow |
| Musical Tiles | Escalating difficulty, visual beat and reduce-motion support |
| Memory Duel | One private timed peek |
| Trivia Showdown | Packs, difficulty, streak and double-point final question |
| Minesweeper Race | Three difficulties, long-press flags, cascade feedback |
| Pictionary Relay | Team-restricted guesses, undo, progressive hints and postgame gallery |
| Pulse Tap | Timing accuracy, combo, timing difficulty windows |
| Sky Stack | Landing ghost and height milestones |
| 8 Ball Pool | First-contact foul and legal ball-in-hand placement |
| Chess Club | Promotion selection, move history, draw offer/accept/decline and resign |
| Air Hockey | Smoothed paddle acceleration, drag-to-paddle and time-step puck drag |
| Slime Volleyball | Spike/dive, serve and rally feedback |
| Cosmic Bumpers | Toy paint-zone bonus and bounded trails |

Modern and legacy render paths were regression-tested. The older TV renderer uses simple compatible drawing; some detailed animations and controls are more expressive on the modern display.

## Verification and known limits

- The 32-mode native Canvas test suite exercises individual screens, shared controllers and the legacy TV render path.
- Actual Chromium emulated a 804×360 CSS-pixel landscape viewport with two browser contexts, native fullscreen, Fill/Fit settings, direct-touch modes, Party Night voting and private Bingo controller. In Fill mode, the Tag canvas occupied 800×316 CSS pixels (99.5% of screen width, with HUD and margins); object-fit was checked to ensure there were no hidden bitmap letterbox bands.
- The actual Pyodide WebAssembly engine started all 32 modes; two direct WebRTC loopback guest peers preserved controller privacy, moved in-game, and continued after signaling stopped. Physical cross-device Wi-Fi remains unverified.
- Backend tests cover crash isolation, admission protection, private snapshots, compatible queue promotion, Party Night, real loopback WS delta/resync and legacy full frames. A 50-room in-process simulated tick smoke is not a public-host load test.
- Physical phone and Smart TV performance, actual cross-device WebRTC on the user's Wi-Fi, Windows installer execution, and actual Render ping still require real hardware verification. Free hosting has CPU/idle limits, and internet distance affects round-trip latency.
- This is a scoped upgrade, not every proposed enhancement in the PDFs: a full localization dictionary, visual pack editor, spectator predictions, date-seeded solo challenge, arbitrary cross-game modifiers, a brand-new music library, wider map sets and every proposed per-game subfeature are future work. Existing content packs/custom JSON, account-free profiles, procedural original SFX/music and visual motion settings remain. No externally copied music or art assets are bundled.

See [mobile/TV test checklist](MOBILE_TV_CHECKLIST.md).
