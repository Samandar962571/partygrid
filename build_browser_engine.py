"""Package pure source directly; no source rewriting, trimming or code slicing."""
from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
ROOT=Path(__file__).resolve().parent
PKG=ROOT/'src'/'partygrid'
PURE=('__init__.py','common.py','registry.py','engine.py','room_features.py','browser_bridge.py','content_packs.py','access.py')
target=ROOT/'web'/'local-engine.zip'
with ZipFile(target,'w',ZIP_DEFLATED) as z:
 for name in PURE:
  file=PKG/name
  if file.exists():z.write(file,'partygrid/'+name)
 for file in sorted((PKG/'games').rglob('*.py')):
  z.write(file,'partygrid/'+file.relative_to(PKG).as_posix())
print('Browser engine archive:',target.stat().st_size,'bytes')
