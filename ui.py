"""Interfaz de nfc-tap: panel de administracion y pagina publica del tag.

El panel es un dashboard clasico (ver DESIGN.md): barra lateral oscura, tarjetas
de indicadores, grafica de area y tabla. Tinta casi negra para las acciones y un
naranja calido como unico acento.
"""
import html
from datetime import datetime, timedelta
from urllib.parse import quote

from core import (DEFAULT_COLOR, INACTIVE_DAYS, KINDS, LOY_MODES, MODES, destination, link_target, links_of,
                  loyalty, query, text_on)

LOY_HELP = {
    "auto": "La visita se suma sola al tocar la tarjeta de caja. Lo más simple; máximo una por día.",
    "pin": "Tu personal escribe el código del negocio en el teléfono del cliente para sumar la visita.",
    "panel": "El toque queda en espera y alguien del negocio lo confirma desde esta pestaña.",
}
MODE_HELP = {
    "page": "Abre una página con todos los botones del restaurante.",
    "review": "Abre directamente la ventana para escribir la reseña en Google.",
    "web": "Abre directamente el sitio web del restaurante.",
}
SWATCHES = ["#0f766e", "#1d4ed8", "#7c3aed", "#be123c", "#c2410c", "#a16207", "#15803d", "#111827"]
TABS = ("resumen", "botones", "recompensas", "apariencia", "tarjeta", "acceso")
KIND_NAMES = {"review": "Reseña Google", "menu": "Menú", "instagram": "Instagram", "facebook": "Facebook",
              "tiktok": "TikTok", "whatsapp": "WhatsApp", "phone": "Llamar", "maps": "Cómo llegar",
              "web": "Sitio web", "other": "Otro enlace"}
QUIET_DAYS = 7      # dias sin toques a partir de los cuales una tarjeta se marca como inactiva


def e(text):
    return html.escape(str(text), quote=True)


def fmt(n):
    return f"{n:,}".replace(",", ".")


def icon(name):
    return f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


ICONS = {
    "grid": '<rect x="4" y="4" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.5"/>'
            '<rect x="4" y="13.5" width="6.5" height="6.5" rx="1.5"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.5"/>',
    "inbox": '<path d="M4 13l2.5-8h11L20 13v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1z"/><path d="M4 13h4.5l1 2h5l1-2H20"/>',
    "gift": '<rect x="4" y="9" width="16" height="11" rx="1.5"/><path d="M3 9h18M12 9v11M12 9c-1-3-5.5-4-5.5-1.5S10 9 12 9zm0 0c1-3 5.5-4 5.5-1.5S14 9 12 9z"/>',
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "chat": '<path d="M4 20l1.3-4.2A8 8 0 1 1 8.4 19z"/>',
    "user": '<circle cx="12" cy="8" r="4"/><path d="M4 21c0-4.4 3.6-7 8-7s8 2.6 8 7"/>',
    "logout": '<path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/><path d="M16 17l5-5-5-5"/><path d="M21 12H9"/>',
    "plus": '<path d="M12 5v14M5 12h14"/>',
    "close": '<path d="M6 6l12 12M18 6L6 18"/>',
    "chev": '<path d="M9 6l6 6-6 6"/>',
    "external": '<path d="M14 4h6v6"/><path d="M20 4l-9 9"/>'
                '<path d="M18 14v5a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1V7a1 1 0 0 1 1-1h5"/>',
    "copy": '<rect x="9" y="9" width="11" height="11" rx="2"/><path d="M5 15V6a2 2 0 0 1 2-2h9"/>',
    "up": '<path d="M12 19V5"/><path d="M6 11l6-6 6 6"/>',
    "trash": '<path d="M4 7h16"/><path d="M10 11v6M14 11v6"/>'
             '<path d="M6 7l1 12a2 2 0 0 0 2 2h6a2 2 0 0 0 2-2l1-12"/><path d="M9 7V4h6v3"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="M20 20l-3.5-3.5"/>',
    "wave": '<path d="M8.5 15.5a5 5 0 0 1 0-7"/><path d="M12 18a8.5 8.5 0 0 0 0-12"/><path d="M15.5 20.5a12 12 0 0 0 0-17"/>',
    "calendar": '<rect x="4" y="5" width="16" height="15" rx="2.5"/><path d="M4 10h16"/><path d="M8.5 3v4M15.5 3v4"/>',
    "pointer": '<path d="M6 4l12 7-5.2 1.6L11 18z"/>',
    "store": '<path d="M4 10l1.5-5h13L20 10"/><path d="M5 10v9h14v-9"/><path d="M4 10h16"/><path d="M10 19v-5h4v5"/>',
    # un icono por tipo de boton
    "review": '<path d="M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1 5.8L12 16.9 6.8 19.6l1-5.8L3.5 9.7l5.9-.8z"/>',
    "menu": '<path d="M7 3v18"/><path d="M5 3v5a2 2 0 0 0 4 0V3"/><path d="M17 3c-2 2-2.5 5-2.5 8H17z"/><path d="M17 3v18"/>',
    "instagram": '<rect x="4" y="4" width="16" height="16" rx="4.5"/><circle cx="12" cy="12" r="3.6"/><path d="M16.8 7.2h.01"/>',
    "facebook": '<path d="M14 21v-8h3l.5-3.5H14V7.6c0-1.1.5-1.9 2-1.9h1.6V2.8c-.6-.1-1.6-.2-2.6-.2-2.6 0-4.3 1.6-4.3 4.4v2.5H8V13h2.7v8"/>',
    "tiktok": '<circle cx="7.5" cy="17" r="3"/><path d="M10.5 17V4c.6 2.6 2.6 4.4 5.5 4.7"/>',
    "whatsapp": '<path d="M4 20l1.3-4.2A8 8 0 1 1 8.4 19z"/>',
    "phone": '<path d="M6 3h3l1.5 4.5-2 1.5a12 12 0 0 0 6.5 6.5l1.5-2L21 15v3a3 3 0 0 1-3 3C10.3 21 3 13.7 3 6a3 3 0 0 1 3-3z"/>',
    "maps": '<path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0c0 5.4-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.4"/>',
    "web": '<circle cx="12" cy="12" r="8.5"/><path d="M3.5 12h17"/><path d="M12 3.5c2.6 2.6 2.6 14.4 0 17"/><path d="M12 3.5c-2.6 2.6-2.6 14.4 0 17"/>',
    "other": '<path d="M10 14a4 4 0 0 0 5.7 0l3-3a4 4 0 0 0-5.7-5.7l-1 1"/><path d="M14 10a4 4 0 0 0-5.7 0l-3 3a4 4 0 0 0 5.7 5.7l1-1"/>',
}


def kind_icon(kind):
    return icon(kind if kind in KINDS else "other")


# ---------- pagina publica (lo que abre el tag) ----------

PUBLIC_CSS = """
:root{--bg:#f6f5f1;--ink:#1d1d1b;--mut:#6b6b66}
@media(prefers-color-scheme:dark){:root{--bg:#141412;--ink:#f0f0ea;--mut:#a3a39b}}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;background:var(--bg);color:var(--ink);font:17px/1.4 system-ui,Segoe UI,Roboto,sans-serif}
main{max-width:440px;margin:0 auto;padding:44px 20px 32px;text-align:center}
.logo{width:92px;height:92px;border-radius:50%;object-fit:cover;margin:0 auto 14px;display:flex;align-items:center;justify-content:center;background:var(--acc);color:var(--on);font-size:40px;font-weight:700}
h1{font-size:24px;margin:0 0 4px}
p{color:var(--mut);margin:0 0 26px}
a.b{display:flex;align-items:center;gap:12px;padding:16px 18px;margin-bottom:12px;border-radius:14px;background:var(--acc);color:var(--on);text-decoration:none;font-weight:600;text-align:left}
a.b span{font-size:22px;line-height:1}
a.b:active{transform:scale(.98)}
"""


def public_page(r, preview=False):
    """preview=True es la vista previa del panel: los botones no cuentan clics."""
    color = r["color"] or DEFAULT_COLOR
    if r["logo"]:
        logo = f'<img class="logo" src="{e(r["logo"])}" alt="">'
    else:
        logo = f'<div class="logo">{e(r["name"][:1].upper())}</div>'
    buttons = ""
    for l in links_of(r["slug"]):
        target = link_target(l, r)
        if not target:
            continue
        href = f'href="{e(target)}" target="_blank" rel="noopener"' if preview else f'href="/go/{l["id"]}"'
        buttons += f'<a class="b" {href}><span>{KINDS.get(l["kind"], KINDS["other"])[0]}</span>{e(l["label"])}</a>'
    tagline = f"<p>{e(r['tagline'])}</p>" if r["tagline"] else "<p></p>"
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>{e(r['name'])}</title>
<style>{PUBLIC_CSS}:root{{--acc:{color};--on:{text_on(color)}}}</style></head><body><main>
{logo}<h1>{e(r['name'])}</h1>{tagline}
{buttons or '<p>Pronto encontrarás aquí nuestras opciones.</p>'}
</main></body></html>"""

# ---------- tarjeta de recompensas (lo que abre la tarjeta de caja) ----------

LOY_CSS = """
main{padding-top:36px}
.logo{width:72px;height:72px;font-size:31px;margin-bottom:10px}
h1{font-size:21px}
.cardx{background:#fff;color:#1d1d1b;border-radius:20px;padding:22px 20px;text-align:left;box-shadow:0 1px 2px rgba(0,0,0,.06),0 10px 30px rgba(0,0,0,.08);margin-bottom:14px}
.cardx h2{font-size:19px;margin:0 0 4px}
.cardx p{margin:0 0 14px;color:#62625c}
.dots{display:flex;flex-wrap:wrap;gap:9px;margin:16px 0 14px}
.dots i{width:38px;height:38px;border-radius:50%;border:2px dashed #c9c8c1;display:grid;place-items:center;color:transparent;font-style:normal;font-weight:700}
.dots i.on{border:0;background:var(--acc);color:var(--on)}
.dots i.last{border-style:solid;border-color:var(--acc)}
.prize{display:block;font-weight:650;color:#1d1d1b}
.win{background:var(--acc);color:var(--on)}.win p{color:inherit;opacity:.9}.win h2{font-size:22px}
.msg{border-radius:14px;padding:12px 14px;margin-bottom:14px;font-weight:600;text-align:left;background:#e3f3ea;color:#11573a}
.msg.err{background:#fdecea;color:#8c1d18}.msg.wait{background:#fff4dc;color:#6d4a00}
form{display:grid;gap:12px;margin:0}
label{display:grid;gap:6px;font-weight:600;font-size:15px;color:#1d1d1b}
input[type=tel],input[type=text],input[type=password]{width:100%;height:52px;border-radius:12px;border:1.5px solid #8f8d86;padding:0 14px;font:inherit;font-size:17px;background:#fff;color:#1d1d1b}
input:focus-visible{outline:3px solid var(--acc);outline-offset:2px}
.ck{grid-template-columns:auto 1fr;align-items:start;gap:10px;font-weight:400;font-size:14.5px;color:#4b4b46}
.ck input{width:20px;height:20px;margin-top:1px}
button.go{height:54px;border:0;border-radius:14px;background:var(--acc);color:var(--on);font:inherit;font-weight:700;cursor:pointer}
.win button.go{background:#fff;color:#1d1d1b}
button.go:active{transform:scale(.98)}
.hp{position:absolute;left:-9999px}
.foot{display:grid;gap:12px;justify-items:center;margin-top:18px;font-size:15px}
.foot a{color:var(--ink);font-weight:600}
.foot button{border:0;background:none;color:var(--mut);font:inherit;font-size:14px;text-decoration:underline;cursor:pointer;padding:8px}
"""
LOY_MSG = {
    "visita": ("", "Visita registrada. Gracias por venir."),
    "hoy": ("", "Tu visita de hoy ya estaba registrada."),
    "canjeado": ("", "Premio canjeado. Que lo disfrutes."),
    "codigo": ("err", "Ese código no es correcto. Pídeselo a quien te atiende."),
    "espera": ("err", "Demasiados intentos. Espera unos minutos."),
    "telefono": ("err", "Escribe un número de WhatsApp válido."),
    "acepta": ("err", "Para guardar tus visitas necesitamos que aceptes."),
}


def loyalty_shell(r, body, refresh=False):
    color = r["color"] or DEFAULT_COLOR
    logo = (f'<img class="logo" src="{e(r["logo"])}" alt="">' if r["logo"]
            else f'<div class="logo">{e(r["name"][:1].upper())}</div>')
    meta = '<meta http-equiv="refresh" content="6">' if refresh else ""
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">{meta}
<meta name="robots" content="noindex"><title>Recompensas · {e(r['name'])}</title>
<style>{PUBLIC_CSS}{LOY_CSS}:root{{--acc:{color};--on:{text_on(color)}}}</style></head><body><main>
{logo}<h1>{e(r['name'])}</h1><p>Tarjeta de cliente frecuente</p>
{body}
</main></body></html>"""


def loyalty_flash(code):
    cls, text = LOY_MSG.get(code, ("", ""))
    return f'<div class="msg {cls}" role="status">{text}</div>' if text else ""


def loyalty_join(r, flash=""):
    """Primera vez: el cliente deja su numero para que sus visitas queden a su nombre."""
    cfg, slug = loyalty(r), e(r["slug"])
    return loyalty_shell(r, f"""{loyalty_flash(flash)}
<div class="cardx"><h2>Cada {cfg['goal']} visitas tienes premio</h2>
  <p><span class="prize">{e(cfg['reward'])}</span>Deja tu número una sola vez y tus visitas se suman solas cuando pagues.</p>
  <form method="post" action="/c/{slug}/join">
    <label>Tu WhatsApp<input type="tel" name="phone" required inputmode="tel" autocomplete="tel" placeholder="300 123 4567"></label>
    <label>Tu nombre <input type="text" name="name" maxlength="40" autocomplete="given-name" placeholder="Opcional"></label>
    <label class="ck"><input type="checkbox" name="consent" value="1" required>
      <span>Acepto que {e(r['name'])} guarde mi número para llevar la cuenta de mis visitas y escribirme sobre mis premios.</span></label>
    <label class="hp" aria-hidden="true">No llenar<input type="text" name="web" tabindex="-1" autocomplete="off"></label>
    <button class="go">Empezar a sumar visitas</button>
  </form></div>
<div class="foot"><a href="/r/{slug}">Ver las opciones de {e(r['name'])}</a></div>""")


def loyalty_card(r, customer, stamps, today, flash=""):
    """La tarjeta del cliente: sus sellos, su premio y lo que falta por confirmar."""
    cfg, slug = loyalty(r), e(r["slug"])
    goal = cfg["goal"]
    shown = min(stamps, goal)
    dots = "".join(f'<i class="{"on" if i < shown else ("last" if i == goal - 1 else "")}">{"✓" if i < shown else ""}</i>'
                   for i in range(goal))
    hello = f"Hola, {e(customer['name'])}" if customer["name"] else "Tu tarjeta"
    left = goal - shown
    progress = ("Ya tienes tu premio." if not left else
                f"Te {'falta 1 visita' if left == 1 else f'faltan {left} visitas'} para tu premio.")
    pin_field = '<label>Código del negocio<input type="password" name="pin" required inputmode="numeric" autocomplete="off" maxlength="6"></label>'
    blocks = loyalty_flash(flash)
    pending = today is not None and today["status"] == "pending"
    if pending:
        blocks += '<div class="msg wait" role="status">Tu visita de hoy está esperando la confirmación en caja. Esta pantalla se actualiza sola.</div>'
    if stamps >= goal:
        how = (f'<form method="post" action="/c/{slug}/redeem">{pin_field}<button class="go">Canjear mi premio</button></form>'
               if cfg["pin"] else "<p>Muestra esta pantalla en caja para que te lo apliquen.</p>")
        blocks += f'<div class="cardx win"><h2>Ganaste: {e(cfg["reward"])}</h2><p>Completaste tus {goal} visitas.</p>{how}</div>'
    blocks += f"""<div class="cardx"><h2>{hello}</h2>
  <div class="dots" role="img" aria-label="{shown} de {goal} visitas">{dots}</div>
  <p style="margin:0"><b style="color:#1d1d1b">{shown} de {goal} visitas.</b> {progress}<span class="prize" style="margin-top:8px">Premio: {e(cfg['reward'])}</span></p></div>"""
    if cfg["mode"] == "pin" and today is None:
        blocks += f"""<div class="cardx"><h2>Registrar la visita de hoy</h2><p>Pídele a quien te atiende que escriba el código.</p>
  <form method="post" action="/c/{slug}/stamp">{pin_field}<button class="go">Sumar visita</button></form></div>"""
    who = e(customer["name"] or "+" + customer["phone"][:-4] + "····")
    blocks += f"""<div class="foot"><a href="/r/{slug}">Ver las opciones de {e(r['name'])}</a>
  <form method="post" action="/c/{slug}/salir"><button>No soy {who}</button></form></div>"""
    return loyalty_shell(r, blocks, refresh=pending)


# ---------- estilos y comportamiento del panel ----------

CSS = """
:root{color-scheme:light;--bg:#f4f4f1;--surface:#fff;--ink:#14161c;--ink-2:#2a2d36;--mut:#646876;--faint:#8b8f9c;
--line:#e7e6e1;--line-2:#d5d4ce;--soft:#f7f7f4;--acc:#f2591a;--acc-ink:#b8400c;--acc-soft:#fff0e8;
--ok:#12805c;--ok-soft:#e4f5ee;--warn:#9a5b06;--warn-soft:#fdf1d8;--bad:#c0362c;--bad-soft:#fdecea;
--side:#14161c;--side-mut:#9a9eab;--side-line:#262932;
--r:14px;--ease-out:cubic-bezier(0.23,1,0.32,1);
--sh:0 1px 2px rgba(20,22,28,.04),0 2px 8px rgba(20,22,28,.04);--sh-lg:0 24px 60px rgba(20,22,28,.22)}
*{box-sizing:border-box}
html{-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:14.5px/1.5 "Segoe UI Variable Text","Segoe UI",system-ui,-apple-system,Roboto,sans-serif;-webkit-font-smoothing:antialiased;accent-color:var(--acc)}
::selection{background:var(--acc);color:#fff}
a{color:inherit;text-underline-offset:3px}
h1{font-size:26px;line-height:1.2;letter-spacing:-.022em;font-weight:650;margin:0;text-wrap:balance}
h2{font-size:15.5px;line-height:1.3;letter-spacing:-.005em;font-weight:650;margin:0}
p{margin:0}
.mut{color:var(--mut)}.small{font-size:13px}
.num{font-variant-numeric:tabular-nums}
.ic{width:18px;height:18px;flex:none;fill:none;stroke:currentColor;stroke-width:1.7;stroke-linecap:round;stroke-linejoin:round}

/* estructura */
.app{display:grid;grid-template-columns:248px minmax(0,1fr);min-height:100vh}
.side{background:var(--side);color:#fff;padding:22px 14px 16px;display:flex;flex-direction:column;gap:26px;position:sticky;top:0;height:100vh}
.brand{display:flex;align-items:center;gap:11px;padding:0 8px;font-weight:650;font-size:16.5px;letter-spacing:-.01em;text-decoration:none}
.logo{width:34px;height:34px;border-radius:10px;background:var(--acc);display:grid;place-items:center;color:#fff;box-shadow:inset 0 1px 0 rgba(255,255,255,.25)}
.nav{display:grid;gap:3px}
.nav small{color:#6d7180;font-size:11.5px;font-weight:600;letter-spacing:.06em;text-transform:uppercase;padding:0 10px 7px}
.nav a{display:flex;align-items:center;gap:11px;height:40px;padding:0 10px;border-radius:9px;color:var(--side-mut);text-decoration:none;font-weight:500;transition:background-color 150ms ease,color 150ms ease}
.nav a.on{background:#23262f;color:#fff;box-shadow:inset 0 0 0 1px #2e323d}
.nav a.on .ic{color:var(--acc)}
.who{margin-top:auto;display:flex;align-items:center;gap:10px;padding:12px 8px 0;border-top:1px solid var(--side-line)}
.who .ini{width:34px;height:34px;border-radius:50%;background:#2a2d38;display:grid;place-items:center;font-weight:650;font-size:14px;flex:none}
.who div{min-width:0;flex:1;line-height:1.3}
.who b{display:block;font-weight:600;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.who span{color:var(--side-mut);font-size:12.5px}
.who button{width:36px;height:36px;border-radius:9px;border:1px solid var(--side-line);background:transparent;color:var(--side-mut);display:grid;place-items:center;cursor:pointer;padding:0;transition:background-color 150ms ease,color 150ms ease}
.side a:focus-visible,.side button:focus-visible{outline:2px solid #fff;outline-offset:2px}
main{padding:30px 36px 64px;max-width:1320px;width:100%;margin:0 auto}
.pagehead{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;flex-wrap:wrap;margin-bottom:24px}
.crumb{font-size:13px;color:var(--mut);margin-bottom:10px;display:flex;align-items:center;gap:4px}
.crumb .ic{width:14px;height:14px}
.title{display:flex;align-items:center;gap:14px;min-width:0}
.acts{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
@media(max-width:900px){.app{grid-template-columns:1fr;grid-template-rows:auto 1fr}
 .side{position:static;height:auto;flex-direction:row;align-items:center;gap:10px;padding:10px 14px}
 .brand span,.nav small,.who div{display:none}.nav{display:flex;gap:4px}.nav a{padding:0 11px}
 .who{margin:0 0 0 auto;padding:0;border:0}.who .ini{display:none}
 main{padding:22px 16px 48px}h1{font-size:22px}}
@media(max-width:520px){.nav a span{display:none}}

/* controles */
.btn{display:inline-flex;align-items:center;justify-content:center;gap:8px;height:40px;padding:0 16px;border-radius:10px;border:1px solid var(--ink);background:var(--ink);color:#fff;font:inherit;font-weight:600;cursor:pointer;text-decoration:none;white-space:nowrap;box-shadow:0 1px 2px rgba(20,22,28,.18),inset 0 1px 0 rgba(255,255,255,.12);transition:transform 160ms var(--ease-out),background-color 150ms ease,border-color 150ms ease}
.btn:active{transform:scale(.97)}
.btn.sec{background:var(--surface);color:var(--ink);border-color:var(--line-2);box-shadow:0 1px 2px rgba(20,22,28,.05)}
.btn.danger{background:transparent;color:var(--bad);border-color:transparent;box-shadow:none}
.btn.sq{width:40px;padding:0}
.btn:focus-visible,input:focus-visible,select:focus-visible,a:focus-visible,summary:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
label.f,.f{display:grid;gap:6px;font-size:13px;font-weight:600}
.f small{font-weight:400;color:var(--mut)}
input,select{width:100%;height:40px;padding:0 12px;border:1px solid var(--line-2);border-radius:10px;background:var(--surface);color:var(--ink);font:inherit;min-width:0;transition:border-color 150ms ease,box-shadow 150ms ease}
input:focus,select:focus{outline:none;border-color:var(--acc);box-shadow:0 0 0 3px var(--acc-soft)}
input::placeholder{color:var(--faint)}
input[type=file]{height:auto;padding:8px}
input[type=color]{width:46px;padding:3px;cursor:pointer}
input[type=radio]{box-shadow:none}
.formgrid{display:grid;gap:16px;max-width:560px}
.formfoot{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin-top:4px}
.av{width:38px;height:38px;border-radius:10px;object-fit:cover;flex:none;display:grid;place-items:center;font-weight:650;font-size:16px}
.av.lg{width:54px;height:54px;border-radius:14px;font-size:22px}
.pill{display:inline-flex;align-items:center;gap:6px;height:24px;padding:0 9px;border-radius:99px;font-size:12.5px;font-weight:600;white-space:nowrap;background:var(--soft);color:var(--mut);border:1px solid var(--line)}
.pill::before{content:"";width:6px;height:6px;border-radius:50%;background:currentColor}
.pill.ok{background:var(--ok-soft);color:var(--ok);border-color:transparent}
.pill.warn{background:var(--warn-soft);color:var(--warn);border-color:transparent}
.pill.plain::before{display:none}

/* tarjetas */
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--r);box-shadow:var(--sh)}
.card.pad{padding:22px}
.cardhead{display:flex;justify-content:space-between;align-items:center;gap:12px;flex-wrap:wrap;padding:18px 22px 0}
.cardhead.rule{padding-bottom:16px;border-bottom:1px solid var(--line)}
.cardbody{padding:18px 22px 22px}
.stack{display:grid;gap:20px}
.kpis{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:16px;margin-bottom:20px}
.kpi{padding:18px 20px;display:grid;gap:12px;position:relative;overflow:hidden}
.kpi .top{display:flex;align-items:center;justify-content:space-between;gap:8px;color:var(--mut);font-size:13px;font-weight:500}
.kpi .chip{width:32px;height:32px;border-radius:9px;background:var(--soft);border:1px solid var(--line);display:grid;place-items:center;color:var(--ink-2)}
.kpi .row{display:flex;align-items:flex-end;justify-content:space-between;gap:10px}
.kpi b{font-size:32px;line-height:1;letter-spacing:-.03em;font-weight:650;font-variant-numeric:tabular-nums}
.kpi .foot{font-size:12.5px;color:var(--mut);min-height:19px;display:flex;align-items:center;gap:6px}
.kpi.hero{background:var(--ink);border-color:var(--ink);color:#fff}
.kpi.hero .top,.kpi.hero .foot{color:#a9adba}
.kpi.hero .chip{background:var(--acc);border-color:transparent;color:#fff}
.dl{display:inline-flex;align-items:center;height:20px;padding:0 7px;border-radius:6px;font-weight:650;font-size:12px;font-variant-numeric:tabular-nums}
.dl.up{background:var(--ok-soft);color:var(--ok)}.dl.down{background:var(--bad-soft);color:var(--bad)}
.spark{width:84px;height:28px;flex:none;overflow:visible}
.spark polyline{fill:none;stroke:var(--acc);stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;vector-effect:non-scaling-stroke}
.spark.flat polyline{stroke:var(--line-2)}
.cols{display:grid;grid-template-columns:minmax(0,1.9fr) minmax(0,1fr);gap:20px;margin-bottom:20px;align-items:stretch}
.two{display:grid;grid-template-columns:repeat(auto-fit,minmax(280px,1fr));gap:20px;align-items:start}
@media(max-width:1180px){.kpis{grid-template-columns:repeat(2,minmax(0,1fr))}.cols{grid-template-columns:1fr}}
@media(max-width:520px){.kpis{gap:10px}.kpi{padding:14px}.kpi b{font-size:26px}.kpi .spark{display:none}}

/* grafica */
.plot{position:relative;height:210px;margin-left:30px}
.plot svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.plot .gl{stroke:var(--line);stroke-width:1;vector-effect:non-scaling-stroke;stroke-dasharray:3 4}
.plot .gl.base{stroke-dasharray:none;stroke:var(--line-2)}
.plot .ln{fill:none;stroke:var(--acc);stroke-width:2.2;stroke-linejoin:round;stroke-linecap:round;vector-effect:non-scaling-stroke}
.plot .yl{position:absolute;left:-30px;width:24px;text-align:right;font-size:11.5px;color:var(--faint);translate:0 -50%;font-variant-numeric:tabular-nums}
.plot .colz{position:absolute;inset:0;display:grid;grid-template-columns:repeat(14,minmax(0,1fr))}
.plot .col{position:relative}
.plot .col i{position:absolute;left:50%;bottom:var(--b);width:9px;height:9px;border-radius:50%;background:var(--surface);border:2.2px solid var(--acc);translate:-50% 50%;opacity:0}
.plot .col.today i{opacity:1;background:var(--acc);box-shadow:0 0 0 4px var(--acc-soft)}
.plot .col::after{content:attr(data-v);position:absolute;left:50%;bottom:calc(var(--b) + 14px);translate:-50% 4px;background:var(--ink);color:#fff;font-size:12px;font-weight:600;padding:5px 9px;border-radius:7px;white-space:nowrap;opacity:0;pointer-events:none;z-index:2;transition:opacity 120ms ease,translate 160ms var(--ease-out)}
.plot .col:nth-child(-n+2)::after{left:0;translate:0 4px}.plot .col:nth-last-child(-n+2)::after{left:auto;right:0;translate:0 4px}
.xl{display:grid;grid-template-columns:repeat(14,minmax(0,1fr));margin:8px 0 0 30px;font-size:11.5px;color:var(--faint);text-align:center;font-variant-numeric:tabular-nums}
.xl .today{color:var(--ink);font-weight:650}
.hb{display:grid;gap:7px;padding:10px 0}
.hb+.hb{border-top:1px solid var(--line)}
.hbt{display:flex;justify-content:space-between;align-items:center;gap:10px}
.hbt>span{display:flex;align-items:center;gap:9px;min-width:0}
.hbt>span>span{min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.hbt em{font-style:normal;color:var(--faint);font-size:12.5px}
.hbt .ic{color:var(--mut);width:16px;height:16px}
.hbt b{font-weight:650;font-variant-numeric:tabular-nums}
.hbb{height:6px;border-radius:99px;background:var(--soft);overflow:hidden}
.hbb i{display:block;height:100%;border-radius:99px;background:var(--acc)}
.empty{padding:34px 22px;text-align:center;color:var(--mut)}

/* tabla */
.search{position:relative;width:260px;max-width:100%}
.search .ic{position:absolute;left:12px;top:11px;color:var(--faint)}
.search input{padding-left:38px}
.tablewrap{overflow-x:auto}
table{width:100%;border-collapse:collapse}
th{font-size:12px;font-weight:600;color:var(--mut);text-align:left;padding:11px 14px;background:var(--soft);border-bottom:1px solid var(--line);white-space:nowrap}
td{padding:13px 14px;border-bottom:1px solid var(--line);vertical-align:middle}
th:first-child,td:first-child{padding-left:22px}th:last-child,td:last-child{padding-right:22px}
tbody tr:last-child td{border-bottom:0}
tbody tr{position:relative;transition:background-color 120ms ease}
td.n,th.n{text-align:right;font-variant-numeric:tabular-nums}
td.n b{font-weight:650}
.rname{display:flex;align-items:center;gap:12px;min-width:0}
.rname a{font-weight:600;text-decoration:none}
.rname a::after{content:"";position:absolute;inset:0}
.rname small{display:block;color:var(--faint);font-size:12.5px}
td.go{width:36px;color:var(--faint)}
@media(max-width:760px){.hide-s{display:none}}

/* restaurante */
.tabs{display:flex;gap:2px;border-bottom:1px solid var(--line-2);margin-bottom:22px;overflow-x:auto}
.tabs a{padding:10px 14px 12px;text-decoration:none;color:var(--mut);font-weight:600;white-space:nowrap;border-bottom:2px solid transparent;margin-bottom:-1px;transition:color 150ms ease}
.tabs a.on{color:var(--ink);border-bottom-color:var(--acc)}
.split{display:grid;grid-template-columns:minmax(0,1fr) 300px;gap:28px;align-items:start}
.js .tab{display:none}.js .tab.on{display:grid}
.tab{gap:20px}
.tab+.tab{margin-top:20px}.js .tab+.tab{margin-top:0}
.tab .kpis{margin-bottom:0}
.prev{position:sticky;top:24px;display:grid;gap:10px;justify-items:center}
.phone{width:290px;height:580px;border:9px solid var(--ink);border-radius:40px;overflow:hidden;background:var(--ink);box-shadow:0 18px 40px rgba(20,22,28,.2)}
.phone iframe{width:100%;height:100%;border:0;border-radius:30px;background:#fff;display:block}
@media(max-width:1240px){.split{grid-template-columns:1fr}.prev{display:none}}
@media(min-width:1241px){.split .kpis{grid-template-columns:repeat(2,minmax(0,1fr))}}
@media(min-width:1500px){.split .kpis{grid-template-columns:repeat(4,minmax(0,1fr))}}
.lk{display:grid;grid-template-columns:40px 150px minmax(0,1fr) auto;gap:8px 10px;align-items:center;padding:16px 22px;border-bottom:1px solid var(--line)}
.lk:last-of-type{border-bottom:0}
.lk.new{background:var(--soft);border-radius:0 0 var(--r) var(--r)}
.lk .em{width:40px;height:40px;border:1px solid var(--line);background:var(--soft);border-radius:10px;display:grid;place-items:center;grid-row:span 2;align-self:start;color:var(--ink-2)}
.lk.new .em{background:var(--surface)}
.lk input[name=url]{grid-column:2/4}
.lk .a{display:flex;gap:6px;align-items:center;grid-column:4;grid-row:1/3}
.lk .n{font-size:12.5px;color:var(--mut);white-space:nowrap;min-width:56px;text-align:right;font-variant-numeric:tabular-nums}
@media(max-width:900px){.lk{grid-template-columns:40px minmax(0,1fr)}.lk .em{grid-row:auto}
 .lk input[name=label],.lk input[name=url],.lk .a{grid-column:1/-1;grid-row:auto}.lk .a{justify-content:flex-end}}
.opts{display:grid;gap:10px}
.opt{display:grid;grid-template-columns:auto 1fr;gap:2px 12px;padding:14px 16px;border:1px solid var(--line-2);border-radius:12px;cursor:pointer;align-items:start;transition:border-color 150ms ease,background-color 150ms ease}
.opt input{width:16px;height:16px;margin-top:4px;padding:0}
.opt b{font-weight:600}.opt small{grid-column:2;color:var(--mut)}
.opt:has(input:checked){border-color:var(--acc);background:var(--acc-soft)}
.swatches{display:flex;gap:8px;flex-wrap:wrap;align-items:center}
.sw{width:28px;height:28px;border-radius:50%;border:2px solid var(--surface);box-shadow:0 0 0 1px var(--line-2);cursor:pointer;padding:0;transition:transform 160ms var(--ease-out)}
.sw:active{transform:scale(.9)}
.linkbox{display:flex;gap:8px;align-items:center}
.linkbox input{background:var(--soft);font-family:ui-monospace,"Cascadia Mono",Consolas,monospace;font-size:13px}
.nfc{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:24px;align-items:start}
.qr{background:#fff;padding:8px;border:1px solid var(--line);border-radius:12px;width:136px;height:136px}
@media(max-width:600px){.nfc{grid-template-columns:1fr}}
ol.steps{margin:0;padding-left:20px;color:var(--mut);display:grid;gap:4px}
.userrow{display:flex;justify-content:space-between;align-items:center;gap:12px;padding:12px 22px;border-bottom:1px solid var(--line)}
.userrow:last-child{border-bottom:0}
.note{padding:12px 14px;border-radius:12px;background:var(--warn-soft);color:var(--warn);font-weight:500}
.alert{padding:11px 14px;border-radius:10px;background:var(--bad-soft);color:var(--bad);font-weight:500}
.zone{border-color:#f3c9c4}

/* dialogo, aviso y login */
dialog{border:0;padding:0;border-radius:18px;width:min(460px,calc(100vw - 28px));box-shadow:var(--sh-lg);color:var(--ink);opacity:1;scale:1;transition:opacity 200ms var(--ease-out),scale 200ms var(--ease-out),overlay 200ms allow-discrete,display 200ms allow-discrete}
dialog::backdrop{background:rgba(20,22,28,.45);backdrop-filter:blur(2px)}
dialog:not([open]){opacity:0;scale:.96}
@starting-style{dialog[open]{opacity:0;scale:.96}}
.dhead{display:flex;justify-content:space-between;align-items:center;padding:20px 22px 0}
.dbody{padding:16px 22px 22px;display:grid;gap:16px}
.dfoot{display:flex;justify-content:flex-end;gap:8px;margin-top:4px}
.toast{position:fixed;left:50%;bottom:24px;z-index:20;max-width:min(420px,calc(100vw - 32px));padding:12px 18px;border-radius:12px;background:var(--ink);color:#fff;box-shadow:var(--sh-lg);font-weight:500;translate:-50% 0;opacity:1;transition:opacity 220ms var(--ease-out),translate 220ms var(--ease-out)}
@starting-style{.toast{opacity:0;translate:-50% 100%}}
.toast.gone{opacity:0;translate:-50% 100%;transition-duration:180ms}
.toast.err{background:var(--bad)}
.login{min-height:100vh;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.1fr)}
.login .pane{display:grid;place-items:center;padding:28px}
.login .box{width:min(360px,100%);display:grid;gap:22px}
.login .art{background:var(--side);color:#fff;display:flex;flex-direction:column;justify-content:space-between;padding:44px;position:relative;overflow:hidden}
.login .art::before{content:"";position:absolute;right:-140px;bottom:-140px;width:520px;height:520px;border-radius:50%;border:1px solid #2a2d38;box-shadow:0 0 0 70px rgba(255,255,255,.015),0 0 0 71px #23262f,0 0 0 150px rgba(255,255,255,.012),0 0 0 151px #1e2129}
.login .art p{font-size:30px;line-height:1.2;letter-spacing:-.02em;font-weight:650;max-width:15ch;position:relative}
.login .art p em{font-style:normal;color:var(--acc)}
@media(max-width:820px){.login{grid-template-columns:1fr}.login .art{display:none}}

@media(hover:hover) and (pointer:fine){
 .btn:hover{background:#2a2d36}.btn.sec:hover{background:var(--soft);border-color:var(--faint)}.btn.danger:hover{background:var(--bad-soft)}
 .nav a:hover{color:#fff}.who button:hover{background:#23262f;color:#fff}
 tbody tr:hover{background:var(--soft)}tbody tr:hover td.go{color:var(--ink)}
 .tabs a:hover{color:var(--ink)}.opt:hover{border-color:var(--faint)}
 .plot .col:hover{background:linear-gradient(to top,rgba(242,89,26,.07),transparent)}
 .plot .col:hover i{opacity:1}.plot .col:hover::after{opacity:1;translate:-50% 0}
 .plot .col:nth-child(-n+2):hover::after,.plot .col:nth-last-child(-n+2):hover::after{translate:0 0}}
@media(prefers-reduced-motion:reduce){.btn,.sw,dialog,.plot .col::after{transition:none}.btn:active,.sw:active{transform:none}
 .toast{transition:opacity 220ms ease}.toast.gone{translate:-50% 0}}
"""

JS = """
document.documentElement.classList.add('js');
// pestañas del restaurante
var tabs = document.querySelectorAll('.tabs a');
function showTab() {
  if (!tabs.length) return;
  var id = location.hash.slice(1), found = false;
  tabs.forEach(function (a) { if (a.hash === '#' + id) found = true; });
  if (!found) id = tabs[0].hash.slice(1);
  tabs.forEach(function (a) { var on = a.hash === '#' + id; a.classList.toggle('on', on); a.setAttribute('aria-current', on ? 'page' : 'false'); });
  document.querySelectorAll('.tab').forEach(function (s) { s.classList.toggle('on', s.id === 'tab-' + id); });
}
tabs.forEach(function (a) { a.addEventListener('click', function (ev) {
  ev.preventDefault(); history.replaceState(null, '', a.hash); showTab(); }); });
showTab();
// aviso: sale por donde entro y limpia la direccion
var toast = document.querySelector('.toast');
if (toast) {
  history.replaceState(null, '', location.pathname + location.hash);
  setTimeout(function () { toast.classList.add('gone'); setTimeout(function () { toast.remove(); }, 200); },
             toast.classList.contains('err') ? 8000 : 4000);
}
document.querySelectorAll('form[data-confirm]').forEach(function (f) {
  f.addEventListener('submit', function (ev) { if (!confirm(f.dataset.confirm)) ev.preventDefault(); }); });
document.querySelectorAll('[data-open]').forEach(function (b) {
  b.addEventListener('click', function () { document.getElementById(b.dataset.open).showModal(); }); });
document.querySelectorAll('[data-close]').forEach(function (b) {
  b.addEventListener('click', function () { b.closest('dialog').close(); }); });
document.querySelectorAll('dialog').forEach(function (d) {
  d.addEventListener('click', function (ev) { if (ev.target === d) d.close(); }); });
var filter = document.querySelector('[data-filter]');
if (filter) filter.addEventListener('input', function () {
  var q = filter.value.trim().toLowerCase(), shown = 0;
  document.querySelectorAll('[data-name]').forEach(function (el) {
    var ok = el.dataset.name.indexOf(q) !== -1; el.hidden = !ok; if (ok) shown++; });
  var none = document.getElementById('none'); if (none) none.hidden = shown > 0;
});
document.querySelectorAll('.sw').forEach(function (b) {
  b.addEventListener('click', function () { document.querySelector('input[name=color]').value = b.dataset.color; }); });
document.querySelectorAll('[data-copy]').forEach(function (b) {
  b.addEventListener('click', function () {
    var input = document.getElementById(b.dataset.copy), label = b.querySelector('span');
    function done() { label.textContent = 'Copiado'; setTimeout(function () { label.textContent = 'Copiar'; }, 1600); }
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(input.value).then(done);
    else { input.select(); document.execCommand('copy'); done(); }
  }); });
if (window.QRCode) document.querySelectorAll('[data-qr]').forEach(function (el) {
  new QRCode(el, {text: el.dataset.qr, width: 118, height: 118}); });
"""


# ---------- piezas comunes ----------

def document(title, body):
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex"><title>{e(title)} · NFC Tap</title><style>{CSS}</style></head>
<body>{body}</body></html>"""


def toast(ok, error):
    if error:
        return f'<div class="toast err" role="alert">{e(error)}</div>'
    return f'<div class="toast" role="status">{e(ok)}</div>' if ok else ""


def shell(user, title, active, body, ok="", error=""):
    """Pagina del panel con la barra lateral. Inyecta el token en cada formulario."""
    admin = user["role"] == "admin"
    home = "/" if admin else f"/p/{user['slug']}"
    items = [("home", home, "Restaurantes" if admin else "Mi restaurante", "grid")]
    if admin:
        items.append(("leads", "/solicitudes", "Solicitudes", "inbox"))
    items.append(("account", "/cuenta", "Mi cuenta", "user"))
    nav = "".join(
        f'<a href="{href}" class="{"on" if key == active else ""}"{" aria-current=page" if key == active else ""}>'
        f'{icon(ic)}<span>{label}</span></a>'
        for key, href, label, ic in items)
    page = document(title, f"""
<div class="app">
<aside class="side">
  <a class="brand" href="{home}"><i class="logo">{icon('wave')}</i><span>NFC Tap</span></a>
  <nav class="nav" aria-label="Principal"><small>Panel</small>{nav}</nav>
  <div class="who"><i class="ini" aria-hidden="true">{e(user['username'][:1].upper())}</i>
    <div><b>{e(user['username'])}</b><span>{'Administrador' if admin else 'Restaurante'}</span></div>
    <form method="post" action="/logout"><button title="Cerrar sesión" aria-label="Cerrar sesión">{icon('logout')}</button></form></div>
</aside>
<main>{body}</main>
</div>
{toast(ok, error)}
<script src="https://cdnjs.cloudflare.com/ajax/libs/qrcodejs/1.0.0/qrcode.min.js"></script>
<script>{JS}</script>""")
    return page.replace("</form>", f'<input type="hidden" name="csrf" value="{e(user["csrf"])}"></form>')


def avatar(r, large=False):
    cls = "av lg" if large else "av"
    if r["logo"]:
        return f'<img class="{cls}" src="{e(r["logo"])}" alt="">'
    color = r["color"] or DEFAULT_COLOR
    return f'<span class="{cls}" style="background:{color};color:{text_on(color)}">{e(r["name"][:1].upper())}</span>'


def last_days(n=14):
    today = datetime.now()
    return [(today - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(n - 1, -1, -1)]


def chart(days, counts):
    """Grafica de area de los toques por dia."""
    W, H = 700, 210
    peak = max(max(counts.values(), default=0), 1)
    pts = []
    for i, d in enumerate(days):
        n = counts.get(d, 0)
        pts.append(((i + .5) * W / len(days), H - 1 - n / peak * (H - 40), n, d))
    line = " ".join(f"{x:.1f},{y:.1f}" for x, y, _, _ in pts)
    area = f"M{pts[0][0]:.1f},{H} L" + " L".join(f"{x:.1f},{y:.1f}" for x, y, _, _ in pts) + f" L{pts[-1][0]:.1f},{H} Z"
    top, mid = H - 1 - (H - 40), H - 1 - (H - 40) / 2
    cols = "".join(
        f'<div class="col{" today" if i == len(pts) - 1 else ""}" style="--b:{(H - y) * 100 / H:.1f}%" '
        f'data-v="{fmt(n)} {"toque" if n == 1 else "toques"} · {d[8:]}/{d[5:7]}"><i></i></div>'
        for i, (x, y, n, d) in enumerate(pts))
    labels = "".join(
        f'<span class="{"today" if i == len(days) - 1 else ""}">{d[8:]}</span>' for i, d in enumerate(days))
    half = f'<span class="yl" style="top:{mid * 100 / H:.1f}%">{fmt(peak // 2)}</span>' if peak >= 2 else ""
    return f"""<div class="plot" role="img" aria-label="Toques por día en los últimos 14 días">
  <svg viewBox="0 0 {W} {H}" preserveAspectRatio="none" aria-hidden="true">
    <defs><linearGradient id="ga" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#f2591a" stop-opacity=".22"/><stop offset="1" stop-color="#f2591a" stop-opacity="0"/></linearGradient></defs>
    <line class="gl" x1="0" x2="{W}" y1="{top}" y2="{top}"/><line class="gl" x1="0" x2="{W}" y1="{mid}" y2="{mid}"/>
    <line class="gl base" x1="0" x2="{W}" y1="{H - 1}" y2="{H - 1}"/>
    <path d="{area}" fill="url(#ga)"/><polyline class="ln" points="{line}"/>
  </svg>
  <span class="yl" style="top:{top * 100 / H:.1f}%">{fmt(peak)}</span>{half}<span class="yl" style="top:100%">0</span>
  <div class="colz">{cols}</div>
</div><div class="xl" aria-hidden="true">{labels}</div>"""


def spark(values):
    peak = max(values, default=0)
    if not peak:
        return '<svg class="spark flat" viewBox="0 0 84 28" aria-hidden="true"><polyline points="0,26 84,26"/></svg>'
    step = 84 / (len(values) - 1)
    pts = " ".join(f"{i * step:.1f},{26 - v / peak * 23:.1f}" for i, v in enumerate(values))
    return f'<svg class="spark" viewBox="0 0 84 28" aria-hidden="true"><polyline points="{pts}"/></svg>'


def delta(now, before):
    if not before:
        return "Sin datos de la semana anterior"
    pct = round((now - before) * 100 / before)
    cls, sign = ("up", "+") if pct >= 0 else ("down", "")
    return f'<span class="dl {cls}">{sign}{pct}%</span> frente a los 7 días anteriores'


def kpi(label, value, ic, foot="", trend=None, hero=False):
    return f"""<div class="card kpi{' hero' if hero else ''}">
  <div class="top"><span>{label}</span><i class="chip">{icon(ic)}</i></div>
  <div class="row"><b>{value}</b>{spark(trend) if trend is not None and not hero else ''}</div>
  <div class="foot">{foot}</div></div>"""


def hbar(label, value, peak, ic="", note=""):
    extra = f" <em>{note}</em>" if note else ""
    return (f'<div class="hb"><div class="hbt"><span>{ic}<span>{label}{extra}</span></span><b>{fmt(value)}</b></div>'
            f'<div class="hbb"><i style="width:{value * 100 // peak if peak else 0}%"></i></div></div>')


def status(last_tap):
    """Estado de la tarjeta segun el ultimo toque ('YYYY-MM-DD HH:MM:SS' o None)."""
    if not last_tap:
        return '<span class="pill">Sin estrenar</span>'
    quiet = (datetime.now() - datetime.strptime(last_tap[:10], "%Y-%m-%d")).days
    if quiet >= QUIET_DAYS:
        return f'<span class="pill warn">Sin toques hace {quiet} días</span>'
    return '<span class="pill ok">Activa</span>'


def opens(r, n_links):
    """Frase corta de lo que abre la tarjeta ahora."""
    if r["mode"] == "page":
        return f"Página con {n_links} {'botón' if n_links == 1 else 'botones'}"
    return MODES.get(r["mode"], r["mode"])


# ---------- vistas ----------

def login_page(error=""):
    alert = f'<div class="alert" role="alert">{e(error)}</div>' if error else ""
    return document("Entrar", f"""
<div class="login">
  <div class="pane"><div class="box">
    <div class="brand" style="padding:0"><i class="logo">{icon('wave')}</i><span>NFC Tap</span></div>
    <div><h1>Entra a tu panel</h1><p class="mut" style="margin-top:6px">Mira cuánto se usan tus tarjetas y cambia lo que abren.</p></div>
    {alert}
    <form class="stack" style="gap:16px" method="post" action="/login">
      <label class="f">Usuario<input name="username" autocomplete="username" autocapitalize="none" required autofocus></label>
      <label class="f">Clave<input name="password" type="password" autocomplete="current-password" required></label>
      <button class="btn">Entrar</button>
    </form>
  </div></div>
  <div class="art" aria-hidden="true"><span class="mut" style="color:#9a9eab">Tarjetas NFC para restaurantes</span>
    <p>Un toque y el cliente ya está <em>dejando su reseña.</em></p></div>
</div>""")


def message_page(text):
    return document(text, f"""
<div class="login" style="grid-template-columns:1fr"><div class="pane"><div class="box">
  <h1>{e(text)}</h1><a class="btn sec" href="/">Volver al panel</a>
</div></div></div>""")


def overview(user, ok="", error=""):
    days = last_days()
    week_start = days[7]
    restaurants = query("SELECT * FROM restaurants ORDER BY name COLLATE NOCASE")
    names = {r["slug"]: r["name"] for r in restaurants}
    per = {}                      # slug -> {dia: toques}
    for row in query("""SELECT slug, substr(ts,1,10) d, COUNT(*) c FROM taps
                        WHERE substr(ts,1,10)>=? GROUP BY slug, d""", (days[0],)):
        per.setdefault(row["slug"], {})[row["d"]] = row["c"]
    seen = {t["slug"]: (t["t"], t["c"]) for t in query("SELECT slug, MAX(ts) t, COUNT(*) c FROM taps GROUP BY slug")}
    n_links = {l["slug"]: l["c"] for l in query("SELECT slug, COUNT(*) c FROM links GROUP BY slug")}
    top = query("""SELECT l.label, l.kind, l.slug, COUNT(*) c FROM clicks k JOIN links l ON l.id=k.link_id
                   WHERE substr(k.ts,1,10)>=? GROUP BY l.id ORDER BY c DESC LIMIT 5""", (week_start,))
    week_clicks = query("SELECT COUNT(*) c FROM clicks WHERE substr(ts,1,10)>=?", (week_start,))[0]["c"]
    all_days = {d: sum(p.get(d, 0) for p in per.values()) for d in days}
    week = sum(all_days[d] for d in days[7:])
    before = sum(all_days[d] for d in days[:7])
    active = sum(1 for s in names if any(per.get(s, {}).get(d, 0) for d in days[7:]))

    rows = ""
    for r in restaurants:
        slug = r["slug"]
        mine = per.get(slug, {})
        last, total = seen.get(slug, (None, 0))
        rows += f"""
      <tr data-name="{e(r['name'].lower())} {e(slug)}">
        <td><div class="rname">{avatar(r)}<div><a href="/p/{e(slug)}">{e(r['name'])}</a><small>/r/{e(slug)}</small></div></div></td>
        <td class="hide-s">{e(opens(r, n_links.get(slug, 0)))}</td>
        <td>{status(last)}</td>
        <td class="n"><b>{fmt(mine.get(days[-1], 0))}</b></td>
        <td class="n">{fmt(sum(mine.get(d, 0) for d in days[7:]))}</td>
        <td class="n hide-s">{fmt(total)}</td>
        <td class="hide-s">{spark([mine.get(d, 0) for d in days])}</td>
        <td class="go">{icon('chev')}</td>
      </tr>"""
    top_peak = top[0]["c"] if top else 0
    ranking = "".join(
        hbar(e(t["label"]), t["c"], top_peak, kind_icon(t["kind"]), e(names.get(t["slug"], ""))) for t in top)
    table = f"""<div class="tablewrap"><table>
      <thead><tr><th>Restaurante</th><th class="hide-s">Al tocar la tarjeta</th><th>Estado</th><th class="n">Hoy</th>
        <th class="n">7 días</th><th class="n hide-s">Total</th><th class="hide-s">14 días</th><th><span hidden>Abrir</span></th></tr></thead>
      <tbody>{rows}</tbody></table></div>
    <p class="empty" id="none" hidden>Ningún restaurante coincide con la búsqueda.</p>""" if restaurants else (
        '<div class="empty">Todavía no hay restaurantes. Crea el primero con «Nuevo restaurante».</div>')

    body = f"""
<div class="pagehead">
  <div><h1>Restaurantes</h1><p class="mut">Actividad de todas las tarjetas NFC.</p></div>
  <button class="btn" type="button" data-open="nuevo">{icon('plus')}Nuevo restaurante</button>
</div>
<div class="kpis">
  {kpi('Toques hoy', fmt(all_days[days[-1]]), 'wave', f'Ayer: {fmt(all_days[days[-2]])}', hero=True)}
  {kpi('Toques en 7 días', fmt(week), 'calendar', delta(week, before), [all_days[d] for d in days])}
  {kpi('Clics en botones en 7 días', fmt(week_clicks), 'pointer', f'{week_clicks * 100 // week} por cada 100 toques' if week else 'Sin toques esta semana')}
  {kpi('Restaurantes', fmt(len(restaurants)), 'store', f'{active} con toques esta semana')}
</div>
<div class="cols">
  <div class="card">
    <div class="cardhead"><h2>Toques por día</h2><span class="small mut">Últimos 14 días</span></div>
    <div class="cardbody">{chart(days, all_days)}</div>
  </div>
  <div class="card">
    <div class="cardhead"><h2>Botones más usados</h2><span class="small mut">7 días</span></div>
    <div class="cardbody" style="padding-top:8px">{ranking or '<p class="mut" style="padding:20px 0">Todavía no hay clics esta semana.</p>'}</div>
  </div>
</div>
<div class="card">
  <div class="cardhead rule"><h2>Todos los restaurantes</h2>
    <div class="search">{icon('search')}<input type="search" data-filter placeholder="Buscar restaurante" aria-label="Buscar restaurante"></div></div>
  {table}
</div>
<dialog id="nuevo" aria-labelledby="nuevo-t">
  <div class="dhead"><h2 id="nuevo-t">Nuevo restaurante</h2>
    <button class="btn danger sq" style="color:var(--mut)" type="button" data-close aria-label="Cerrar">{icon('close')}</button></div>
  <form class="dbody" method="post" action="/add">
    <label class="f">Nombre<input name="name" required maxlength="80" autofocus></label>
    <label class="f">Place ID de Google <small>Opcional. Crea el botón de reseña.</small><input name="place_id" placeholder="ChIJ..."></label>
    <label class="f">Sitio web <small>Opcional.</small><input name="website" placeholder="https://..."></label>
    <div class="dfoot"><button class="btn sec" type="button" data-close>Cancelar</button><button class="btn">Crear restaurante</button></div>
  </form>
</dialog>"""
    return shell(user, "Restaurantes", "home", body, ok, error)


def kind_select(current="review"):
    opts = "".join(
        f'<option value="{k}"{" selected" if k == current else ""}>{e(KIND_NAMES[k])}</option>'
        for k in KINDS)
    return f'<select name="kind" aria-label="Tipo de botón">{opts}</select>'


def link_clicks(slug):
    return {c["link_id"]: c["c"] for c in query(
        "SELECT link_id, COUNT(*) c FROM clicks WHERE link_id IN (SELECT id FROM links WHERE slug=?) GROUP BY link_id",
        (slug,))}


def tab_summary(r, days, links):
    slug = r["slug"]
    per = {row["d"]: row["c"] for row in query(
        "SELECT substr(ts,1,10) d, COUNT(*) c FROM taps WHERE slug=? AND substr(ts,1,10)>=? GROUP BY d",
        (slug, days[0]))}
    total = query("SELECT COUNT(*) c FROM taps WHERE slug=?", (slug,))[0]["c"]
    week = sum(per.get(d, 0) for d in days[7:])
    before = sum(per.get(d, 0) for d in days[:7])
    counts = link_clicks(slug)
    devices = query("SELECT device, COUNT(*) c FROM taps WHERE slug=? GROUP BY device ORDER BY c DESC", (slug,))
    all_clicks = sum(counts.values())
    click_peak = max(counts.values(), default=0)
    by_button = "".join(hbar(e(l["label"]), counts.get(l["id"], 0), click_peak, kind_icon(l["kind"])) for l in links)
    by_phone = "".join(
        hbar(e(d["device"]), d["c"], devices[0]["c"], note=f'{d["c"] * 100 // (total or 1)}%') for d in devices)
    return f"""
<section class="tab" id="tab-resumen">
  <div class="kpis">
    {kpi('Toques hoy', fmt(per.get(days[-1], 0)), 'wave', f'Ayer: {fmt(per.get(days[-2], 0))}', hero=True)}
    {kpi('Toques en 7 días', fmt(week), 'calendar', delta(week, before), [per.get(d, 0) for d in days])}
    {kpi('Toques en total', fmt(total), 'store', 'Desde que se creó')}
    {kpi('Clics en botones', fmt(all_clicks), 'pointer', f'{all_clicks * 100 // total} por cada 100 toques' if total else 'Todavía sin toques')}
  </div>
  <div class="card">
    <div class="cardhead"><h2>Toques por día</h2><span class="small mut">Últimos 14 días</span></div>
    <div class="cardbody">{chart(days, per)}</div>
  </div>
  <div class="two">
    <div class="card">
      <div class="cardhead"><h2>Clics por botón</h2><span class="small mut">Desde que se creó</span></div>
      <div class="cardbody" style="padding-top:8px">{by_button or '<p class="mut" style="padding:16px 0">Este restaurante no tiene botones.</p>'}</div>
    </div>
    <div class="card">
      <div class="cardhead"><h2>Teléfonos</h2><span class="small mut">Con qué tocaron la tarjeta</span></div>
      <div class="cardbody" style="padding-top:8px">{by_phone or '<p class="mut" style="padding:16px 0">Todavía no hay toques.</p>'}</div>
    </div>
  </div>
</section>"""


def tab_buttons(r, links):
    slug = e(r["slug"])
    counts = link_clicks(r["slug"])
    rows = "".join(f"""
    <form class="lk" method="post" action="/link/{l['id']}/save">
      <span class="em">{kind_icon(l['kind'])}</span>
      {kind_select(l['kind'])}
      <input name="label" value="{e(l['label'])}" aria-label="Texto del botón" maxlength="60">
      <input name="url" value="{e(l['url'])}" aria-label="Enlace"
             placeholder="{'Usa el Place ID del restaurante' if l['kind'] == 'review' else 'https://...'}">
      <div class="a"><span class="n">{fmt(counts.get(l['id'], 0))} clics</span>
        <button class="btn sec">Guardar</button>
        <button class="btn sec sq" formaction="/link/{l['id']}/up" title="Subir" aria-label="Subir">{icon('up')}</button>
        <button class="btn danger sq" formaction="/link/{l['id']}/delete" title="Quitar" aria-label="Quitar">{icon('trash')}</button></div>
    </form>""" for l in links)
    note = "" if r["mode"] == "page" else (
        '<div class="note">La tarjeta está en modo directo, así que estos botones no se muestran. '
        'Cámbialo en la pestaña Tarjeta NFC.</div>')
    return f"""
<section class="tab" id="tab-botones">
  {note}
  <div class="card">
    <div class="cardhead rule"><h2>Botones de la página</h2><span class="small mut">En el orden en que los ve el cliente</span></div>
    {rows or '<div class="empty">Todavía no hay botones. Agrega el primero aquí abajo.</div>'}
    <form class="lk new" method="post" action="/links/{slug}/add">
      <span class="em">{icon('plus')}</span>
      {kind_select()}
      <input name="label" placeholder="Texto (opcional)" aria-label="Texto del botón nuevo" maxlength="60">
      <input name="url" placeholder="Enlace, usuario o teléfono" aria-label="Enlace del botón nuevo">
      <div class="a"><button class="btn">Agregar</button></div>
    </form>
  </div>
  <p class="mut small">En WhatsApp y Llamar basta el número con código de país. El botón de reseña sin enlace usa el Place ID del restaurante.</p>
</section>"""


def tab_loyalty(r, base):
    """Recompensas: configuracion, tarjeta de caja, visitas por aprobar y clientes."""
    cfg, slug = loyalty(r), e(r["slug"])
    goal = cfg["goal"]
    link = f"{base}/c/{r['slug']}"
    today = datetime.now()
    month_ago = (today - timedelta(days=30)).strftime("%Y-%m-%d")
    people = query("""SELECT c.*,
        (SELECT COUNT(*) FROM visits v WHERE v.customer_id=c.id AND v.status='ok') n,
        (SELECT MAX(ts) FROM visits v WHERE v.customer_id=c.id AND v.status='ok') last,
        (SELECT COUNT(*) FROM redemptions x WHERE x.customer_id=c.id) used
        FROM customers c WHERE c.slug=? ORDER BY last DESC, c.id DESC""", (r["slug"],))
    waiting = query("""SELECT v.id, v.ts, c.name, c.phone FROM visits v JOIN customers c ON c.id=v.customer_id
                       WHERE v.slug=? AND v.status='pending' ORDER BY v.id""", (r["slug"],))
    month = query("SELECT COUNT(*) c FROM visits WHERE slug=? AND status='ok' AND substr(ts,1,10)>=?", (r["slug"], month_ago))[0]["c"]
    prizes = query("SELECT COUNT(*) c FROM redemptions WHERE slug=?", (r["slug"],))[0]["c"]

    def away(p):
        return (today - datetime.strptime(p["last"][:10], "%Y-%m-%d")).days if p["last"] else None
    inactive = sum(1 for p in people if (away(p) or 0) >= INACTIVE_DAYS)

    rows = ""
    for p in people:
        stamps = max(p["n"] - p["used"] * goal, 0)
        days = away(p)
        ready = stamps >= goal
        if days is None:
            seen = '<span class="pill">Sin visitas</span>'
        elif days >= INACTIVE_DAYS:
            seen = f'<span class="pill warn">Hace {days} días</span>'
        else:
            seen = "Hoy" if days == 0 else ("Ayer" if days == 1 else f"Hace {days} días")
        name = e(p["name"] or "Sin nombre")
        first = p["name"].split()[0] if p["name"] else ""
        text = (f"Hola{' ' + first if first else ''}, te extrañamos en {r['name']}. "
                f"Llevas {min(stamps, goal)} de {goal} visitas para tu premio: {cfg['reward']}. ¡Te esperamos!")
        redeem_btn = (f'<button class="btn sec" formaction="/customer/{p["id"]}/redeem">{icon("gift")}Canjear</button>' if ready else "")
        rows += f"""
      <tr>
        <td><b>{name}</b><small style="display:block" class="mut num">+{e(p['phone'])}</small></td>
        <td class="num">{min(stamps, goal)} de {goal}{' <span class="pill ok">Premio listo</span>' if ready else ''}</td>
        <td class="num">{fmt(p['n'])}</td>
        <td>{seen}</td>
        <td><form method="post" action="/customer/{p['id']}/delete" class="acts" style="justify-content:flex-end;flex-wrap:nowrap"
              data-confirm="¿Borrar a {name} con sus visitas y premios?">
          {redeem_btn}
          <a class="btn sec sq" href="https://wa.me/{e(p['phone'])}?text={quote(text)}" target="_blank" rel="noopener" title="Escribirle por WhatsApp" aria-label="Escribir a {name} por WhatsApp">{icon('chat')}</a>
          <button class="btn danger sq" title="Borrar cliente" aria-label="Borrar a {name}">{icon('trash')}</button></form></td>
      </tr>"""
    table = f"""<div class="tablewrap"><table>
      <thead><tr><th>Cliente</th><th>Sellos</th><th>Visitas</th><th>Última visita</th><th><span hidden>Acciones</span></th></tr></thead>
      <tbody>{rows}</tbody></table></div>""" if people else (
        '<div class="empty">Todavía no hay clientes. Aparecen aquí cuando tocan la tarjeta de caja y dejan su número.</div>')

    queue = "".join(f"""
    <form class="userrow" method="post" action="/visit/{w['id']}/approve">
      <span><b>{e(w['name'] or 'Sin nombre')}</b> <span class="mut num">+{e(w['phone'])} · {e(w['ts'][11:16])}</span></span>
      <span class="acts"><button class="btn">{icon('check')}Confirmar visita</button>
        <button class="btn danger" formaction="/visit/{w['id']}/reject">Rechazar</button></span>
    </form>""" for w in waiting)
    queue = f"""
  <div class="card">
    <div class="cardhead rule"><h2>Visitas por confirmar</h2><span class="small mut">{len(waiting)} en espera</span></div>
    {queue}
  </div>""" if waiting else ""

    opts = "".join(f"""
        <label class="opt"><input type="radio" name="loy_mode" value="{m}"{' checked' if cfg['mode'] == m else ''}>
          <b>{e(text)}</b><small>{LOY_HELP[m]}</small></label>""" for m, text in LOY_MODES.items())
    off = "" if cfg["on"] else '<div class="note">Las recompensas están apagadas: la tarjeta de caja abre la página normal del negocio.</div>'
    return f"""
<section class="tab" id="tab-recompensas">
  {off}
  <div class="kpis">
    {kpi('Clientes registrados', fmt(len(people)), 'user', 'Dejaron su número', hero=True)}
    {kpi('Visitas en 30 días', fmt(month), 'calendar', 'Confirmadas')}
    {kpi('Premios canjeados', fmt(prizes), 'gift', f'Uno cada {goal} visitas')}
    {kpi('Clientes inactivos', fmt(inactive), 'wave', f'Sin volver hace {INACTIVE_DAYS} días o más')}
  </div>
  {queue}
  <div class="card">
    <div class="cardhead rule"><h2>Clientes</h2><span class="small mut">Los más recientes primero</span></div>
    {table}
  </div>
  <div class="card pad">
    <form class="formgrid" method="post" action="/loyalty/{slug}">
      <h2>Programa de recompensas</h2>
      <label class="opt"><input type="checkbox" name="loy_on" value="1"{' checked' if cfg['on'] else ''}>
        <b>Recompensas activas</b><small>El cliente suma una visita cada vez que toca la tarjeta de caja al pagar.</small></label>
      <label class="f">Visitas para el premio <small>El premio se gana al completar esta cantidad.</small>
        <input name="loy_goal" type="number" min="2" max="20" value="{goal}" required style="max-width:120px"></label>
      <label class="f">Premio <small>Lo que ve el cliente, por ejemplo «20% de descuento» o «Un corte gratis».</small>
        <input name="loy_reward" value="{e(r['loy_reward'])}" maxlength="80" placeholder="20% de descuento"></label>
      <div class="f">Cómo se confirma cada visita
        <div class="opts" style="margin-top:6px">{opts}</div></div>
      <label class="f">Código del negocio <small>De 4 a 6 números. Lo escribe tu personal en el teléfono del cliente. Si lo defines, también sirve para canjear premios.</small>
        <input name="loy_pin" value="{e(cfg['pin'])}" inputmode="numeric" maxlength="6" autocomplete="off" placeholder="Sin código" style="max-width:160px"></label>
      <div class="formfoot"><button class="btn">Guardar recompensas</button></div>
    </form>
  </div>
  <div class="card pad">
    <div class="nfc">
      <div class="stack" style="gap:16px">
        <div><h2>Tarjeta de caja</h2><p class="mut small">Es una tarjeta aparte de las de las mesas: va junto a la caja y el cliente la toca al pagar. Solo esta suma visitas.</p></div>
        <div class="linkbox"><input id="cajalink" value="{e(link)}" readonly aria-label="Enlace de la tarjeta de caja">
          <button class="btn sec" type="button" data-copy="cajalink">{icon('copy')}<span>Copiar</span></button></div>
        <p class="mut small">Se graba igual que la tarjeta de mesa, con NFC Tools y este enlace.</p>
      </div>
      <div><div class="qr" data-qr="{e(link)}"></div><p class="mut small" style="text-align:center;margin-top:6px">QR para la caja</p></div>
    </div>
  </div>
</section>"""


def tab_look(r):
    slug = e(r["slug"])
    color = r["color"] or DEFAULT_COLOR
    swatches = "".join(
        f'<button type="button" class="sw" style="background:{c}" data-color="{c}" aria-label="Color {c}"></button>'
        for c in SWATCHES)
    remove = (f'<button class="btn danger" formaction="/logo/{slug}/remove" formnovalidate>Quitar logo</button>'
              if r["logo"] else "")
    return f"""
<section class="tab" id="tab-apariencia">
  <div class="card pad">
    <form class="formgrid" method="post" action="/edit/{slug}">
      <input type="hidden" name="tab" value="apariencia">
      <h2>Datos de la página</h2>
      <label class="f">Nombre del restaurante<input name="name" value="{e(r['name'])}" required maxlength="80"></label>
      <label class="f">Frase bajo el nombre <small>Aparece en la página que ve el cliente.</small>
        <input name="tagline" value="{e(r['tagline'])}" placeholder="Gracias por visitarnos" maxlength="120"></label>
      <div class="f">Color de la marca <small>Es el color de los botones en la página del cliente.</small>
        <div class="swatches"><input type="color" name="color" value="{e(color)}" aria-label="Color de la marca">{swatches}</div></div>
      <div class="formfoot"><button class="btn">Guardar cambios</button></div>
    </form>
  </div>
  <div class="card pad">
    <form class="formgrid" method="post" action="/logo/{slug}" enctype="multipart/form-data">
      <div class="title">{avatar(r, large=True)}<div><h2>Logo</h2><p class="mut small">PNG, JPG o WebP de hasta 2 MB. Mejor cuadrado.</p></div></div>
      <input type="file" name="logo" accept="image/png,image/jpeg,image/webp" required aria-label="Archivo del logo">
      <div class="formfoot"><button class="btn sec">Subir logo</button>{remove}</div>
    </form>
  </div>
</section>"""


def tab_card(r, base, admin):
    slug = e(r["slug"])
    link = f"{base}/r/{r['slug']}"
    opts = "".join(f"""
        <label class="opt"><input type="radio" name="mode" value="{m}"{' checked' if r['mode'] == m else ''}>
          <b>{e(text)}</b><small>{MODE_HELP[m]}</small></label>""" for m, text in MODES.items())
    danger = f"""
  <div class="card pad zone">
    <form class="formgrid" method="post" action="/delete/{slug}"
          data-confirm="¿Eliminar {e(r['name'])} con sus botones, accesos y estadísticas? No se puede deshacer.">
      <div><h2>Eliminar restaurante</h2><p class="mut small">Borra sus botones, accesos y estadísticas. Las tarjetas ya grabadas dejarán de funcionar.</p></div>
      <div class="formfoot"><button class="btn danger" style="border-color:#f3c9c4">{icon('trash')}Eliminar restaurante</button></div>
    </form>
  </div>""" if admin else ""
    return f"""
<section class="tab" id="tab-tarjeta">
  <div class="card pad">
    <div class="nfc">
      <div class="stack" style="gap:16px">
        <div><h2>Enlace de la tarjeta</h2><p class="mut small">Se graba una sola vez. Lo que abre se cambia desde este panel.</p></div>
        <div class="linkbox"><input id="taglink" value="{e(link)}" readonly aria-label="Enlace de la tarjeta">
          <button class="btn sec" type="button" data-copy="taglink">{icon('copy')}<span>Copiar</span></button></div>
        <ol class="steps small">
          <li>Abre NFC Tools en el teléfono y elige Escribir.</li>
          <li>Añade un registro de tipo URL y pega este enlace.</li>
          <li>Pulsa Escribir y acerca la tarjeta o el sticker.</li>
        </ol>
      </div>
      <div><div class="qr" data-qr="{e(link)}"></div><p class="mut small" style="text-align:center;margin-top:6px">QR de respaldo</p></div>
    </div>
  </div>
  <div class="card pad">
    <form class="formgrid" method="post" action="/edit/{slug}">
      <input type="hidden" name="tab" value="tarjeta">
      <h2>Al tocar la tarjeta</h2>
      <div class="opts">{opts}</div>
      <label class="f">Place ID de Google <small>Identifica al restaurante en Google para la reseña. Se obtiene en el
        <a href="https://developers.google.com/maps/documentation/places/web-service/place-id" target="_blank" rel="noopener">buscador de Place ID</a>.</small>
        <input name="place_id" value="{e(r['place_id'])}" placeholder="ChIJ..."></label>
      <label class="f">Sitio web<input name="website" value="{e(r['website'])}" placeholder="https://..."></label>
      <div class="formfoot"><button class="btn">Guardar cambios</button></div>
    </form>
  </div>
  {danger}
</section>"""


def tab_access(r):
    slug = e(r["slug"])
    users = query("SELECT * FROM users WHERE role='owner' AND slug=? ORDER BY username", (r["slug"],))
    rows = "".join(f"""
    <form class="userrow" method="post" action="/user/{u['id']}/delete" data-confirm="¿Quitar el acceso de {e(u['username'])}?">
      <span class="title" style="gap:10px">{icon('user')}<b>{e(u['username'])}</b></span><button class="btn danger">Quitar acceso</button>
    </form>""" for u in users)
    return f"""
<section class="tab" id="tab-acceso">
  <div class="card">
    <div class="cardhead rule"><h2>Usuarios del restaurante</h2><span class="small mut">{len(users)} con acceso</span></div>
    {rows or '<div class="empty">Nadie del restaurante tiene acceso todavía. Créalo aquí abajo.</div>'}
  </div>
  <div class="card pad">
    <form class="formgrid" method="post" action="/access/{slug}">
      <div><h2>Dar acceso</h2><p class="mut small">Con este usuario el restaurante solo ve y edita lo suyo. Si el usuario ya existe aquí, se le cambia la clave.</p></div>
      <label class="f">Usuario<input name="username" autocapitalize="none" autocomplete="off" required></label>
      <label class="f">Clave <small>Mínimo 8 caracteres. Entrégasela al restaurante; podrá cambiarla.</small>
        <input name="password" autocomplete="off" required minlength="8"></label>
      <div class="formfoot"><button class="btn">Dar acceso</button></div>
    </form>
  </div>
</section>"""


def detail(user, r, base, ok="", error=""):
    admin = user["role"] == "admin"
    slug = e(r["slug"])
    days = last_days()
    links = links_of(r["slug"])
    last = query("SELECT MAX(ts) t FROM taps WHERE slug=?", (r["slug"],))[0]["t"]
    names = [("resumen", "Resumen"), ("botones", "Botones"), ("recompensas", "Recompensas"), ("apariencia", "Apariencia"), ("tarjeta", "Tarjeta NFC")]
    if admin:
        names.append(("acceso", "Acceso"))
    tabs = "".join(f'<a href="#{key}">{label}</a>' for key, label in names)
    crumb = f'<div class="crumb"><a href="/">Restaurantes</a>{icon("chev")}<span>{e(r["name"])}</span></div>' if admin else ""
    body = f"""
<div class="pagehead">
  <div>{crumb}<div class="title">{avatar(r, large=True)}
    <div><h1>{e(r['name'])}</h1>
      <div class="acts" style="margin-top:7px">{status(last)}<span class="pill plain">{e(opens(r, len(links)))}</span></div></div></div></div>
  <div class="acts"><a class="btn sec" href="/r/{slug}?preview=1" target="_blank" rel="noopener">{icon('external')}Ver como cliente</a></div>
</div>
<nav class="tabs" aria-label="Secciones">{tabs}</nav>
<div class="split">
  <div>
    {tab_summary(r, days, links)}
    {tab_buttons(r, links)}
    {tab_loyalty(r, base)}
    {tab_look(r)}
    {tab_card(r, base, admin)}
    {tab_access(r) if admin else ''}
  </div>
  <aside class="prev" aria-label="Vista previa">
    <div class="phone"><iframe src="/r/{slug}?preview=1" title="Vista previa de la página del cliente" loading="lazy"></iframe></div>
    <span class="small mut">{'Vista previa' if r['mode'] == 'page' else 'Vista previa de la página; la tarjeta ahora salta directo'}</span>
  </aside>
</div>"""
    return shell(user, r["name"], "home", body, ok, error)


def leads_page(user, ok="", error=""):
    """Solicitudes de demostracion que llegan desde la landing."""
    leads = query("SELECT * FROM leads ORDER BY id DESC")
    rows = ""
    for l in leads:
        digits = "".join(ch for ch in l["phone"] if ch.isdigit())
        extra = "".join(f'<small style="display:block;white-space:normal">{e(t)}</small>' for t in (l["message"], l["page"]) if t)
        rows += f"""
      <tr>
        <td class="num">{e(l['ts'][:16])}</td>
        <td><b>{e(l['name'])}</b></td>
        <td>{e(l['place'])}<small style="display:block" class="mut">{e(l['kind'])}</small></td>
        <td><a href="https://wa.me/{digits}" target="_blank" rel="noopener">{e(l['phone'])}</a></td>
        <td class="mut small" style="max-width:340px">{extra or '—'}</td>
        <td><form method="post" action="/solicitud/{l['id']}/delete" data-confirm="¿Eliminar la solicitud de {e(l['name'])}?">
          <button class="btn danger sq" title="Eliminar" aria-label="Eliminar solicitud de {e(l['name'])}">{icon('trash')}</button></form></td>
      </tr>"""
    table = f"""<div class="tablewrap"><table>
      <thead><tr><th>Fecha</th><th>Nombre</th><th>Local</th><th>Teléfono</th><th>Mensaje y página armada</th><th><span hidden>Acciones</span></th></tr></thead>
      <tbody>{rows}</tbody></table></div>""" if leads else (
        '<div class="empty">Todavía no hay solicitudes. Llegan aquí cuando alguien llena el formulario de la landing.</div>')
    body = f"""
<div class="pagehead"><div><h1>Solicitudes</h1><p class="mut">Personas que pidieron una demostración desde la landing.</p></div>
  <div class="acts"><a class="btn sec" href="/landing" target="_blank" rel="noopener">{icon('external')}Ver la landing</a></div></div>
<div class="card">{table}</div>"""
    return shell(user, "Solicitudes", "leads", body, ok, error)


def account(user, ok="", error=""):
    body = f"""
<div class="pagehead"><div><h1>Mi cuenta</h1><p class="mut">Sesión iniciada como {e(user['username'])}.</p></div></div>
<div class="card pad" style="max-width:640px">
  <form class="formgrid" method="post" action="/password">
    <h2>Cambiar clave</h2>
    <label class="f">Clave actual<input name="current" type="password" autocomplete="current-password" required></label>
    <label class="f">Clave nueva <small>Mínimo 8 caracteres.</small>
      <input name="password" type="password" autocomplete="new-password" required minlength="8"></label>
    <div class="formfoot"><button class="btn">Cambiar clave</button></div>
  </form>
</div>"""
    return shell(user, "Mi cuenta", "account", body, ok, error)
