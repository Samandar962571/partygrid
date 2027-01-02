"""Package pure source with reproducible metadata for stable browser builds."""
from pathlib import Path
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
PKG = ROOT / 'src' / 'partygrid'
PURE = ('__init__.py', 'common.py', 'registry.py', 'engine.py', 'room_features.py',
        'browser_bridge.py', 'content_packs.py', 'access.py')
target = ROOT / 'web' / 'local-engine.zip'
files = [PKG / name for name in PURE] + sorted((PKG / 'games').rglob('*.py'))
with ZipFile(target, 'w', ZIP_DEFLATED) as archive:
    for file in files:
        info = ZipInfo('partygrid/' + file.relative_to(PKG).as_posix(), (1980, 1, 1, 0, 0, 0))
        info.compress_type = ZIP_DEFLATED
        info.external_attr = 0o644 << 16
        archive.writestr(info, file.read_bytes())
print('Browser engine archive:', target.stat().st_size, 'bytes')
