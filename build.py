"""Stage the candy game for ZCode Sites (static).

Builds .zcode-site/stage/ with:
  start.sh            - static server launcher (from the deploy skill template)
  static-server.mjs   - zero-dependency static file server
  dist/index.html     - the game (import map rewritten to local vendor files)
  dist/bg.webp        - background image
  dist/vendor/three/   - locally vendored Three.js (no CDN dependency on the phone)
"""
import os
import shutil
import pathlib

ROOT = pathlib.Path(__file__).parent
STAGE = ROOT / ".zcode-site" / "stage"
DIST = STAGE / "dist"
SRC_HTML = ROOT / "match3-3d.html"

# Rewrite the CDN import map to the locally vendored copies so the game
# doesn't depend on unpkg being reachable from the phone.
IMPORTMAP_REPLACEMENTS = {
    "https://unpkg.com/three@0.160.0/build/three.module.js":
        "/vendor/three/build/three.module.js",
    "https://unpkg.com/three@0.160.0/examples/jsm/":
        "/vendor/three/addons/",
}

STATIC_SERVER_SRC = (pathlib.Path(
    r"C:\Users\louis\.zcode\cli\plugins\cache\zcode-plugins-official"
    r"\zcode-site\0.5.0\skills\site-deploy\templates\static-server.mjs"))

START_SH = """#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")"
SITE_DIR=dist
export SPA_FALLBACK=0
export PORT="${PORT:-3000}"
exec node static-server.mjs "$SITE_DIR"
"""


def main():
    # Fresh stage each build
    if STAGE.exists():
        shutil.rmtree(STAGE)
    DIST.mkdir(parents=True, exist_ok=True)

    # 1. index.html with local import map
    html = SRC_HTML.read_text(encoding="utf-8")
    for cdn, local in IMPORTMAP_REPLACEMENTS.items():
        assert cdn in html, f"expected {cdn} in html"
        html = html.replace(cdn, local)
    (DIST / "index.html").write_text(html, encoding="utf-8")

    # 2. background image
    shutil.copy2(ROOT / "bg.webp", DIST / "bg.webp")

    # 3. vendored Three.js
    shutil.copytree(ROOT / "vendor", DIST / "vendor")

    # 4. static server + start script
    shutil.copy2(STATIC_SERVER_SRC, STAGE / "static-server.mjs")
    (STAGE / "start.sh").write_text(START_SH, newline="\n")

    # report size
    total = sum(f.stat().st_size for f in DIST.rglob("*") if f.is_file())
    print(f"staged: {DIST}")
    print(f"dist files: {sum(1 for f in DIST.rglob('*') if f.is_file())}, ~{total/1e6:.2f} MB")


if __name__ == "__main__":
    main()
