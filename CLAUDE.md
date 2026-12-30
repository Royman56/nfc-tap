# nfc-tap

Panel y página pública para tarjetas/stickers NFC de restaurantes. Responder en español.

- Python sin dependencias: `core.py` (datos y reglas), `ui.py` (HTML y estilos), `app.py` (servidor).
- Ejecutar: `python app.py --lan` (puerto 8765; el 8000 lo usa otra aplicación del usuario).
- Datos en `nfc.db` y `uploads/`, fuera de git. No borrar el restaurante `restaurante-demo`: hay un sticker físico grabado con `/r/restaurante-demo`.
- Para probar con sesión iniciada sin tocar la clave de admin, crear una sesión temporal con `core.new_session(...)` y borrarla al terminar.

## Landing y video demo

- `landing.py` es la landing pública: se sirve en `/` sin sesión y en `/landing`. El contacto se fija con `NFC_WHATSAPP` y `NFC_EMAIL` (o las constantes del archivo).
- `site/demo.html` es la animación del demo; `node tools/render_demo.mjs` la exporta a `site/demo.mp4` y `site/demo-poster.jpg` (usa Edge y ffmpeg). `site/panel.jpg` es una captura del panel.
- No inventar precios, cifras de resultados ni testimonios en la landing.
- Versiones guardadas en `site/versiones/`: v1 (sin interacción) y v2 (portada interactiva, antes del rediseño de cabecera, tarjetas y formulario). Se ven en `/landing-v1` y `/landing-v2`.
- El formulario «Pide tu demostración» guarda en la tabla `leads` (POST `/solicitud`, público, con campo trampa y tope de 5 por IP cada 10 min). El administrador las ve en `/solicitudes`. Son datos personales: no sacarlos de `nfc.db`.

- `python tools/export_static.py` genera `dist/` (solo la landing, estática) para Netlify u otro hosting estático. Ahí el formulario usa Netlify Forms y no existen el panel ni `/r/...`. Hay que regenerarla tras cambiar `landing.py`.

## Skills de diseño

Instaladas en `.claude/skills/`: `emil-design-eng`, `design-taste-frontend` e `impeccable`.

El usuario autorizó el 2026-12-30, para pulir el diseño del panel de este proyecto:

- que `impeccable` descargue y ejecute su programa auxiliar;
- que el hook automático de `design-taste-frontend` (`scripts/gate.mjs`) se ejecute.

La autorización cubre ese uso en este proyecto, no otros.
