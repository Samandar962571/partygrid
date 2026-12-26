"""Verify release bundling, thumbnail atlas geometry, and deterministic outputs."""
from __future__ import annotations

import hashlib
import re
import subprocess
import sys
from pathlib import Path
from PIL import Image, ImageOps, ImageChops, ImageStat

ROOT = Path(__file__).resolve().parents[1]
WEB = ROOT / "web"
sys.path.insert(0, str(ROOT / "scripts"))
import build_assets as builder


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    old_paths = [
        "art.js", "platform_art.js", "extra_drive.js", "extra_table.js", "extra_party.js",
        "v7_party.js", "v7_table.js", "v7_sports.js", "v8_table.js", "v8_stack.js", "v8_bump.js",
    ]
    assert all(not (WEB / p).exists() for p in old_paths), "Renderer sources should live under web/games"
    modern, tv = builder.build_bundles()
    modern_src = modern.read_text()
    tv_src = tv.read_text()
    modern_sources = builder.sources(builder.MODERN)
    legacy_sources = builder.sources(builder.LEGACY)
    assert len(modern_sources) >= 5 and len(legacy_sources) >= 6
    for p in modern_sources:
        assert p.relative_to(WEB).as_posix() in modern_src
        assert p.relative_to(WEB).as_posix() not in tv_src
    for p in legacy_sources:
        assert p.relative_to(WEB).as_posix() in modern_src and p.relative_to(WEB).as_posix() in tv_src
    # Legacy renderer sources are intentionally ES5 syntax. Catch obvious regressions
    # (the runtime VM test separately verifies the six legacy globals).
    assert not re.search(r"\b(?:const|let|class|async|await)\b|=>|\?\.|\?\?|\x60", tv_src)
    subprocess.run(["node", "--check", str(modern)], check=True)
    subprocess.run(["node", "--check", str(tv)], check=True)

    source_hashes = {p: digest(p) for p in WEB.glob("thumb-*.png")}
    atlas, css, info = builder.build_atlas()
    assert len(info["modes"]) == 32
    assert (info["columns"], info["rows"]) == (4, 8)
    assert info["tile_width"] * 9 == info["tile_height"] * 16
    assert atlas.stat().st_size < sum(p.stat().st_size for p in source_hashes) // 2
    css_text = css.read_text()
    assert f"background-size:{info['columns']*100}% {info['rows']*100}%;" in css_text
    with Image.open(atlas) as sprite:
        assert sprite.format == "WEBP" and sprite.size == (info["width"], info["height"])
        tw, th = info["tile_width"], info["tile_height"]
        for mode, (col, row) in info["modes"].items():
            assert f'[data-thumb="{mode}"]' in css_text
            assert f"background-position:{builder.pct(col, info['columns'])} {builder.pct(row, info['rows'])};" in css_text
            crop = sprite.crop((col*tw,row*th,(col+1)*tw,(row+1)*th)).convert("RGB")
            with Image.open(WEB / f"thumb-{mode}.png") as original:
                target = ImageOps.fit(original.convert("RGB"), (tw, th), method=Image.Resampling.LANCZOS)
            mean = sum(ImageStat.Stat(ImageChops.difference(crop, target)).mean) / 3
            assert mean < 10, f"Wrong or visually damaged atlas tile for {mode}: mean error {mean}"
    assert source_hashes == {p: digest(p) for p in WEB.glob("thumb-*.png")}, "Source PNGs were modified"

    # Repeated builds should not change bytes. SW cache revision additionally
    # tracks public app/shell assets, so unrelated parent edits may update SW.
    before = {p: digest(p) for p in (modern,tv,atlas,css)}
    builder.build_bundles();builder.build_atlas()
    assert before == {p: digest(p) for p in (modern,tv,atlas,css)}
    cache = builder.stamp_service_worker()
    assert re.fullmatch(r"partygrid-static-v10-[0-9a-f]{16}", cache)
    assert cache in (WEB/"sw.js").read_text()
    print(f"PASS asset bundling: {len(modern_sources)+len(legacy_sources)} organized renderers, ES5 TV modules")
    print(f"PASS WebP atlas: {info['count']} original PNGs unchanged; each atlas tile and CSS offset verified")
    print(f"PASS deterministic output: {modern.stat().st_size:,} + {tv.stat().st_size:,} JS bytes, {atlas.stat().st_size:,} atlas bytes")
    print(f"PASS revision marker: {cache}")


if __name__ == "__main__":
    main()
