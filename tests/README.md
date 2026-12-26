# Regression tests

Run these commands from the PartyGrid project root (Python 3.10+; Node 20+ for Canvas checks):

```bash
python -m pip install -e '.[online,dev]'
npm ci
python build_browser_engine.py
python scripts/build_assets.py
npm run check:js
python -m pytest -q
```

Build the Python archive before the static assets because the service-worker cache revision includes the archive's bytes.

- `test_architecture.py`: pure authoritative API, automatic game discovery, exact browser ZIP imports, optional room checkpoint recovery and the public static file boundary.
- `test_content_packs.py`: validation and private/public game content.
- `test_regression.py`: runs the original rule and HTTP suites in `tests/checks/` in isolated subprocesses with ephemeral loopback ports and temporary output directories. Native Canvas checks render all 32 game states using simulated modern and legacy TV DOMs, in both controller/individual layouts and TV Potato/High quality.
- `test_build_assets.py` and `test_assets_sw.js`: deterministic bundles/atlas, sprite geometry and service-worker static-only cache/privacy regression; invoked by the pytest wrapper.
- `test_online.py` includes real loopback HTTP/WebSocket behavior and local signaling relay message filtering, but not a full peer-to-peer media/network negotiation.

Use `python -m pytest -q -m integration` for only loopback transport checks, or `python -m pytest -q -m native_canvas` for the rendering suite. `python tests/run_checks.py` also runs the standalone legacy Python checks without pytest, and `python tests/run_checks.py --canvas` runs the Canvas suites. `npm run check:js` compiles the JavaScript files and parses the TV bundle and sources as ES5.

Without the optional online/Node test dependencies, their pytest checks report explicit skips; CI installs both and requires native Canvas. Real phone/TV remote controls, device performance, and a complete cross-device WebRTC connection still require hardware/network testing.

An optional actual WASM + direct WebRTC loopback test is included at tests/checks/check_wasm_p2p.cjs. Install the additional test-only packages with npm install --no-save pyodide@0.27.7 werift and run node tests/checks/check_wasm_p2p.cjs from the repository root, after building the archive. The production browser local transport is tested with actual WebRTC data channels bound to loopback; no real phone/TV hardware is simulated by that test.

V13 adds per-family game mechanics and options regression files (`test_v13_*.py`), mode-specific host option validation and a max-player selected-map/options smoke test; `test_v13_juice.js` checks bounded client feedback. Mobile Chromium additionally checks Advanced Pulse options, private Trivia lifeline, actual hidden controls and stale viewport Sky Stack. No physical device FPS claim.

V14 adds 32 reference-led visual renderers and `test_v14_visual.js` registry + reversible paper input geometry checks. The Chromium smoke tests the paper mapping with a real drawing action, and retains V13 mobile/transport checks.
