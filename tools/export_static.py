"""Exporta la landing como sitio estatico en dist/ para subirla a Netlify (o cualquier hosting estatico).

    python tools/export_static.py

Solo sale la landing: el panel, las tarjetas (/r/...) y las estadisticas necesitan el servidor de Python.
El formulario de demostracion pasa a usar Netlify Forms: las solicitudes llegan al panel de Netlify, no a nfc.db.
"""
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import landing  # noqa: E402

SITE, DIST = ROOT / "site", ROOT / "dist"


def static(html):
    """Quita lo que depende del servidor: los enlaces al panel y el envio del formulario."""
    html = re.sub(r'<a [^>]*href="/login"[^>]*>.*?</a>', "", html)
    return html.replace(
        '<form class="dform" method="post" action="/solicitud">',
        '<form class="dform" name="demostracion" method="post" action="/gracias/#contacto" '
        'data-netlify="true" netlify-honeypot="web"><input type="hidden" name="form-name" value="demostracion">')


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


if DIST.exists():
    shutil.rmtree(DIST)
write(DIST / "index.html", static(landing.landing_page(True, True)))
write(DIST / "gracias" / "index.html", static(landing.landing_page(True, True, sent=True)))
for v in ("v1", "v2"):
    write(DIST / f"landing-{v}" / "index.html", static((SITE / "versiones" / f"landing-{v}.html").read_text(encoding="utf-8")))
write(DIST / "demo" / "index.html", (SITE / "demo.html").read_text(encoding="utf-8").replace('url("fonts/', 'url("/fonts/'))
for name in ("demo.mp4", "demo-poster.jpg", "panel.jpg"):
    (DIST / "media").mkdir(exist_ok=True)
    shutil.copy2(SITE / name, DIST / "media" / name)
shutil.copytree(SITE / "fonts", DIST / "fonts")
write(DIST / "_redirects", "/landing  /  301\n")
write(DIST / "_headers", "/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n")

files = [p for p in DIST.rglob("*") if p.is_file()]
print(f"dist/ listo: {len(files)} archivos, {sum(p.stat().st_size for p in files) / 1e6:.1f} MB")
