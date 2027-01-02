"""Include only public web assets in installed distributions."""
from pathlib import Path
from setuptools import setup
from setuptools.command.build_py import build_py

ROOT = Path(__file__).resolve().parent
PUBLIC = {'.html', '.css', '.js', '.mjs', '.png', '.webp', '.jpg', '.jpeg',
          '.svg', '.ico', '.json', '.webmanifest', '.woff2', '.txt', '.xml'}

class BuildWeb(build_py):
    def run(self):
        super().run()
        source = ROOT / 'web'
        destination = Path(self.build_lib) / 'partygrid' / '_web'
        for file in sorted(source.rglob('*')):
            relative = file.relative_to(source)
            if any(part.startswith('.') for part in relative.parts) or file.is_symlink() or not file.is_file():
                continue
            if file.suffix.lower() not in PUBLIC and relative.as_posix() != 'local-engine.zip':
                continue
            out = destination / relative
            out.parent.mkdir(parents=True, exist_ok=True)
            out.write_bytes(file.read_bytes())
        for name in ('LICENSE', 'QR-LICENSE.txt'):
            out = destination / name
            out.write_bytes((ROOT / name).read_bytes())

setup(cmdclass={'build_py': BuildWeb})
