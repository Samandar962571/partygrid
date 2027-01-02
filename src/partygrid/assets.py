"""Public web root resolution. Never serves Python source, secrets or repository files."""
from pathlib import Path, PurePosixPath
import mimetypes,os
_package = Path(__file__).resolve().parent
_source = _package.parents[1] / 'web'
_default = _package / '_web' if (_package / '_web' / 'index.html').is_file() else _source
WEB_ROOT = Path(os.environ.get('PARTYGRID_WEB_ROOT', _default)).resolve()
EXTENSIONS={'.html','.css','.js','.mjs','.png','.webp','.jpg','.jpeg','.svg','.ico','.json','.webmanifest','.woff2','.zip'}
ROUTES={'/':'index.html','/tv':'tv.html','/tv/':'tv.html'}
def resolve_asset(request_path):
    name=ROUTES.get(request_path,request_path.lstrip('/'))
    if not name or '\\' in name or '\x00' in name:return None
    p=PurePosixPath(name)
    if p.is_absolute() or any(part.startswith('.') or part=='..' for part in p.parts):return None
    if p.suffix.lower() not in EXTENSIONS or (p.suffix.lower()=='.zip' and p.as_posix()!='local-engine.zip'):return None
    f=(WEB_ROOT/Path(*p.parts)).resolve()
    if not f.is_relative_to(WEB_ROOT) or not f.is_file():return None
    return f
def mime(file):
    return {'.js':'application/javascript','.mjs':'application/javascript','.webmanifest':'application/manifest+json','.webp':'image/webp','.zip':'application/zip'}.get(file.suffix.lower(),mimetypes.guess_type(file.name)[0] or 'application/octet-stream')
