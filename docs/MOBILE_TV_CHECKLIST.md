# V12 real-device playtest checklist

Use a modern Android browser and at least two devices on the same trusted Wi-Fi. Also test an older TV with /tv using online or standalone LAN.

1. Launch the current deployed site, verify /health reports 12.1.0. In Chrome, refresh; allow the new service worker to update. Install PartyGrid from the browser menu if you want browser chrome hidden.
2. Create individual online or local room; add a second player. Start Bomb Tag. Rotate to landscape, tap fullscreen if prompted. Check that the game bitmap fills the viewport and is not confined to a central 16:9 rectangle. Change Settings → Landscape board → Fit to preserve the original aspect if desired. No part of the arena should be cropped in Fill.
3. Verify movement joystick, Jump/Dash, and left-handed settings. Release finger, change tabs and return; movement should not get stuck.
4. Test Chess, Pool, Bingo, Ludo, Trivia, Minesweeper, drawing and Hockey: check direct taps, long-press flag, drag hockey, drawing pen controls and no irrelevant joystick. Shared screen phones show their own cards/Bingo board, never private opponent content.
5. Test Party Night with friends; vote before Match 1 and the next match, confirm finale double points and scoreboard. Join mid-match and confirm queued guest watches until eligible.
6. Play the same game first online, then browser Local Wi-Fi, then optional standalone LAN. Note the connection label and ping. Observe rendering smoothness, input latency, sound and reduced-motion. Separately record phone model, browser version, Wi-Fi vs cellular, players, game, and graphics quality.
7. On an older TV open /tv; select Auto or Potato. Create shared room, scan QR and check gameplay and controls. The modern browser-local host needs a modern device and initial internet.

Automated mobile emulation: install Playwright and its Chromium, build assets, then run python tests/mobile_browser_smoke.py; optional environment PARTYGRID_CHROMIUM points to a compatible Chromium executable. Local regression: python -m pytest -q, npm run check:js.
