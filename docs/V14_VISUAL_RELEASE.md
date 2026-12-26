# PartyGrid V14 — reference-led visual rebuild

The owner clarified that V13's gameplay and map additions were not the visual transformation requested. V14 adds **32 separate newly drawn Canvas presentations**, explicitly following the individual "After" sketches in the Master Upgrade Book. The sketches are conceptual art; V14 follows their palettes, shapes and visual hierarchy but uses the real position, physics, rules, input coordinates, data and available map geometry. It is not a screenshot overlay or a claim that every visual or mechanic in concept sketches was implemented pixel-for-pixel.

## New default game visuals

- Color Clash: cyan/pink connected glossy paint lobes, expressive square mascots, large territory percentage bar and final frenzy.
- Chaos Kitchen: peach checker floor, distinct stations, recipe ticket and friendly chef mascots. Choose station maps for chopping/stove/serve gameplay.
- Mini Golf: bright course, simple walls/sand/flag, dotted aim, power readout. Obstacles remain real authoritative course geometry.
- Stickman Party: clean themed gradient platform stage, colorful outlined platforms and clear flags; stage-specific HUD remains.
- Mystery Manor: six-room presentation on manor and corresponding themed rooms, readable clues/name tags. Hidden roles remain private.
- Draw & Decode: purple studio with cream framed paper, actual transformed strokes and inverse touch mapping, private word/hint header; real drawing tools below board.
- Gravity Race: dark space lab, high-contrast obstacle tracks, checkpoints, directional motion cues.
- Bomb Tag: purple platform arena, large cartoon holder/marker, clear fuse urgency, actual platforms and boosts.
- Stickman Clash: reference-style ice ring and cracks, bold characters and charge/shrink HUD.
- Light Trails: dark field with thick connected glowing colored paths, actual grid and pickups.
- Gem Dash: deep green/variant palette, gold walls and faceted gems, bank and jackpot readout.
- Color Cards: green felt, floating private cards, directional arrow, last-card state and bright playable cards.
- Bingo 25: purple table, cream cells, pink stamps and golden called ball, private one-away highlight.
- Ludo Lane: burgundy board, colorful rounded home zones, more expressive pawns and clear dice; original tap mapping.
- Cosmic Bumpers: purple asteroid field, outlined colorful paint cells and central drift zones.
- Neon Circuit Racing: dark oval/shaped real tracks on green or map-specific background, vivid curb dots, toy cars and focused lap/gates.
- Turbo Tag: dark neon arena, clean obstacles/bank, colored toy cars and spark trails.
- Soccer Shuffle: vivid green real pitch, crowd dots, bigger friendly player markers, actual moving ball and score.
- Prop Hunt: warm toy-room furnishings and scanner indicators; no private hiding positions leaked.
- Freeze Tag: icy field, block barriers, ice-tag effects, larger mascots.
- Delivery Dash: green city layout, lanes, destination shops, parcel and express cues.
- Musical Tiles: purple disco stage, glowing safe tiles, real visual beat and player positions.
- Memory Duel: blue themed board, clearly rendered flipped cards and expressive player icons.
- Trivia Showdown: purple studio, cream question panel and contrasting answer options, real answer status and player scores.
- Minesweeper Race: colored terrain, high-legibility cell/flag state and actual lives/score.
- Pictionary Relay: framed drawing gallery from the actual completed entries and artist state.
- Pulse Tap: dark purple neon notes and target lines, both real single-ring and four-lane modes.
- Sky Stack: night-to-sky cloud palette, colorful large tower segments, actual separate player towers/next pieces, compact eight-player layout.
- 8 Ball Pool: emerald cloth with uncluttered aim line, pockets, actual spin/turn controls.
- Chess Club: warm board and high-contrast original circular symbols, clocks/captured/move display, legal input unchanged.
- Air Hockey: dark neon rink, bright mallets, dotted true puck trail and score; drag mapping preserved.
- Slime Volleyball: coral sunset, warm sand, expressive slimes, actual ground/net/ball positions and power/rally HUD.

## Compatibility and performance

- New visual renderer registry is separate from existing controls/action labels and authoritative game modules. All 32 entries default to the redesign on modern browsers and the ES5 TV page; individual browser users can choose `Settings > Game visuals > V13 Classic` to use the older art while keeping game rules.
- Drawing frame is the only intentional coordinate transformation: input is inverse-mapped and TV/PC shared cursors are forward-mapped; actual stored lines stay in the original 960 × 540 coordinate space. Other clickable geometry follows V13's engine coordinates.
- V13 room settings, maps, local/online transports and mobile full-viewport safeguards are retained. New graphics are original code-native vectors, with bounded effects/caches and reduced-motion/low quality behavior; no copied art or music.
- All 32 thumbnails regenerated from example game state, static asset cache revision regenerated. Modern and ES5 bundles include the visual kit and family renderer modules. Full package includes the V14 versioned browser engine archive.

## Verification

- Independent game family render tests included actual public snapshots, multiple maps, low/reduced quality, desktop/mobile-size/TV views and state mutation checks. Integrated capture verifies all 32 on the same example V13/V14 states, all default modes, and max-player reduced-motion modes: 96 new renderer captures. [The private proof booklet delivered to the owner compares all 32 with the source concept.]
- Automated rule/transport/asset regressions, JS/ES5 and renderer registration, Chromium mobile smoke including exact Draw & Decode framed drawing mapping, fullscreen bounds/direct taps, shared TV privacy; actual WebAssembly 32-mode startup and direct WebRTC loopback checked. Physical Android/TV FPS and network latency still require real-device playtests.
- This is a visual rebuild, not a new 32-game mechanics expansion. V13's future proposals remain listed in V13_RELEASE.md; concept-only elements that would require new game rules were not fabricated in the renderer.
