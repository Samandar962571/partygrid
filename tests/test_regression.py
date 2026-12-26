"""Pytest entry points for deterministic rule scripts and real loopback APIs."""
import importlib.util
import os
import pytest

from run_checks import PYTHON_CHECKS, HTTP_CHECKS, python_check, canvas_available, canvas_check

CASES=[pytest.param(name,marks=pytest.mark.integration if name in HTTP_CHECKS else ())
       for name in PYTHON_CHECKS]

@pytest.mark.parametrize('name',CASES,ids=PYTHON_CHECKS)
def test_standalone_regressions(name,tmp_path):
    if name=='test_online.py' and importlib.util.find_spec('aiohttp') is None:
        pytest.skip('Install .[online] or requirements.txt for WebSocket integration.')
    python_check(name,tmp_path)

@pytest.mark.native_canvas
def test_native_canvas_render_and_controller_views(tmp_path):
    if not canvas_available():
        if os.environ.get('PARTYGRID_REQUIRE_CANVAS')=='1':
            pytest.fail('Node Canvas dependency missing; run npm ci.')
        pytest.skip('Optional native Canvas test dependency unavailable; run npm ci.')
    canvas_check(tmp_path)

def test_release_asset_build_and_service_worker_privacy(tmp_path):
    """Run the deterministic atlas + service-worker checks, not just collect their files."""
    import shutil
    import sys
    from pathlib import Path
    from run_checks import execute
    node=shutil.which('node')
    if not node:
        if os.environ.get('PARTYGRID_REQUIRE_CANVAS')=='1':pytest.fail('Node required for asset and service worker tests.')
        pytest.skip('Node unavailable for asset/service worker tests.')
    here=Path(__file__).resolve().parent
    execute([sys.executable,str(here/'test_build_assets.py')],tmp_path)
    execute([node,str(here/'test_assets_sw.js')],tmp_path)
