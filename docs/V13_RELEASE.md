# PartyGrid V13 — game variety and feedback

V13 implements a playable, incremental interpretation of the owner's 69-page PartyGrid Master Upgrade Book. All 32 existing games receive scoped upgrades, with priority set on the P1 modes. This is not a pixel-for-pixel recreation of concept sketches or implementation of every proposal. Defaults remain accessible, with advanced options in the host lobby. Online private rooms, browser-hosted WebRTC Local Play, standalone LAN installers, original 32-mode catalog, shared controllers, privacy boundaries and the V12.1 mobile clipping/portrait hotfix are retained.

## Shared systems

- Short rule/round intro, public-score-driven points pop and bounded client-only score rings (at most 12), final-ten-second timer emphasis, per-game short procedural sound cues, existing result confetti, and reduced-motion / graphics effects controls. No new recordings, external music or artwork. Existing original visual beat/audio workflow retained.
- Mode-specific host options are validated server-side and exposed in a collapsed Advanced panel, plus expanded maps; no new required controls. Default gameplay and room/API authority remain. Host can change rules in lobby only. Browser and TV renderers retain their separate compatibility paths.
- Hide all movement controls with high-specificity CSS when game logic hides them. This addresses a legacy `display:contents!important` rule that could make hidden joystick/buttons visible. Mobile fullscreen viewport remains bounded; regression checks include actual visibility, not just hidden attributes.
- All 32 thumbnail previews refreshed from live game-engine sample snapshots/renderers (representative selectable maps, not mocked concept art), generated WebP atlas and browser ZIP/cache regenerated. No per-frame full image downloads.

## Game-by-game implemented scope

| Game | Implemented V13 improvements |
| --- | --- |
| Color Clash | Bounded paint-loop enclosure, final-ten-second frenzy, splat pickup; Factory conveyor ownership rows, Garden walls, Portal arena; glossy tiles/territory HUD. |
| Chaos Kitchen | Truck/Ship/Split maps with chop, cook, serve stations, difficulty/time and order feedback; bot behavior; themed counters. |
| Mini Golf Battle | Beach/Castle/Space/Neon, sand friction and matching guidance; three-hole Tour with authoritative cumulative scoring. |
| Stickman Party | Sky/Lava/Candy styles, backwards memory variant, larger mascots and stage UI. |
| Mystery Manor | Train/Station partitions, configured discussion time, private clues/votes, thematic art. |
| Draw & Decode | Close-guess feedback without revealing the answer, paper board and clearer art. |
| Gravity Race | Lab/Cave/Space fixed reachable layouts and checkpoints, safe-spaced path variations. |
| Bomb Tag | Spring pads, cartoon wall rebound, Neon portal pair, highlighted holder; preserves original random countdown and transfer rule. |
| Stickman Clash | Ice/Rotating/Posts maps; idle charge, edge rescue, configurable ring shrink, visual rings. |
| Light Trails | Warp/Obstacle City, eraser pickup, selectable trail speed and glow. |
| Gem Dash | Ruins/Ice/Jungle/Bank, optional carry-and-deposit scoring and bot target adjustments. |
| Color Cards | Optional draw stacking, sorted hand consistent with taps; private hand projection, one-card public announcement and themed table/events. |
| Bingo 25 | Selectable turn time, themed board, private one-call-away hint, last-call rings and readable stamps. |
| Ludo Lane | Optional capture bonus roll, auto sole legal move, adjustable turn time, themes and normal/fast/off animation. |
| Cosmic Bumpers | Belt/Moon arenas, drift/gravity zones and paint-pop chains; paths pass original clearance regressions. |
| Neon Circuit Racing | Shaped themed tracks and collision/gate geometry, item boxes, draft/slipstream, steering assist and single-lap option, cached background. |
| Turbo Tag | Stadium/Ice/Construction, optional spark banking and target scores, team format and pickup shields. |
| Soccer Shuffle | Ice map, ball-speed setting, curve shot/goalie dive and clearer ball/goal effects. |
| Prop Hunt | Toy room/Kitchen/Garage, hide time, scan limits and private movement options; secret disguise remains private. |
| Freeze Tag | Glacier walls, real collisions, rescue chain scoring and ice-themed art. |
| Delivery Dash | Downtown/Village/Harbour, traffic slowdown and express feedback. |
| Musical Tiles | Disco/Festival, selectable visual beat tempo, shrinking claim areas and clearer tile feedback. |
| Memory Duel | 4x4/6x6, Animals/Space/Food themes and selectable turn time, private timed peek/flip motion. |
| Trivia Showdown | Original Science/Cricket/Cinema categories, question count/time, private one-use wrong-answer removal, catch-up score (no money), studio visuals. |
| Minesweeper Race | Field/Snow/Moon themes, optional shared mistake budget and cascade feedback. |
| Pictionary Relay | Configurable drawing time, continuous-line challenge, artist queue and frame. |
| Pulse Tap | Optional four-lane direct taps/phone buttons, three beat tempos; original single-ring mode retained. |
| Sky Stack | Rooftop City/Moon variants, glue/heavy blocks, optional target height and preview, wind/gravity differences. |
| 8 Ball Pool | Server-side side spin selection, cloth skins, aim guide and optional turn clock, pocket feedback. |
| Chess Club | Optional per-side clock, timeout result, board themes, larger pieces, check/capture feedback; legal moves/promotion/draw/resign retained. |
| Air Hockey | Neon/Ice/Space with friction differences, difficulty-adjusted mallet/puck, goal limit and match-point power puck. |
| Slime Volleyball | Rooftop/Snow, wind/gravity/ball size, eleven-point mode, super-spike meter, team role indicators and landing shadow. |

## Deliberately deferred

Full generic JSON-driven map authoring, entirely new character-animation pipeline, detailed camera/cut-scene/replay systems, every proposed new game mode and rule, full six/nine-hole golf courses, fully separate Mystery roles, new kitchen throwing/complex fire mechanics, randomized long scrolling courses, explicit Color Cards one-card penalty, multiple Bingo cards/voice, chess puzzles and full move review, 2v2/multi-puck hockey, shared tower co-op, memory triple/co-op variants, two simultaneous relay artists, actual audio beat calibration/hold notes, and real-device balancing remain future work. Content packs use original text; no commercial recordings, branded art, or wagering. See the original Master Upgrade Book for design proposals, not as a promise that each sketch exists.

## Testing and release workflow

Each game family was implemented independently and tested before integration. The final V13 branch is a reviewable release candidate; do not merge until all CI checks pass. Physical low-end Android 8-player FPS, Smart TV remote behavior, and real network performance require hardware playtests; native Canvas timing samples are not actual device FPS. Local validation: 116 pytest checks passed (two non-failing aiohttp advisory warnings); JS and ES5 checks passed; Chromium mobile smoke passed including four-lane options, private Trivia hint, touch controls, fullscreen bounds and shared Bingo; actual Pyodide archive started all 32 modes and direct WebRTC loopback retained controller privacy, movement and play after signaling loss. Existing tests cover rule regression, privacy, transport, mobile touch/fullscreen, archive, cache versioning and rendering. Rebuild with `python build_browser_engine.py && python scripts/build_assets.py` before deployment. A future contribution should isolate one game per PR where practical.
