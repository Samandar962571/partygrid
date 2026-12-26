"""Portable helper functions for isolated regression checks."""
import os
import socket
import tempfile
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

def free_port():
    """Select an available loopback port (strings match PORT env contract)."""
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
        sock.bind(('127.0.0.1', 0))
        return str(sock.getsockname()[1])

def artifact_path(name):
    """Never overwrite generated web files or global /tmp fixture names."""
    root=Path(os.environ.get('PARTYGRID_TEST_ARTIFACTS', tempfile.gettempdir()))/'partygrid-checks'
    root.mkdir(parents=True, exist_ok=True)
    return root / name

class _Assets(HTMLParser):
    def __init__(self):
        super().__init__();self.paths=[]
    def handle_starttag(self, tag, attrs):
        a=dict(attrs)
        value=a.get('src') if tag=='script' else a.get('href') if tag=='link' and a.get('rel') in ('stylesheet','manifest') else None
        if not value:return
        u=urlsplit(value)
        if not u.scheme and not u.netloc:self.paths.append('/'+u.path.lstrip('/'))

def local_asset_paths(html):
    parser=_Assets();parser.feed(html.decode() if isinstance(html,bytes) else html)
    return parser.paths

def verify_page_assets(get,path='/'):
    paths=local_asset_paths(get(path))
    assert paths, 'No local page assets found for '+path
    for asset in paths:
        try:
            assert get(asset),asset
        except Exception as exc:
            raise AssertionError('Missing or broken asset '+asset+' referenced by '+path) from exc
    return paths
