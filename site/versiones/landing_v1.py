"""Landing publica de NFC Tap: la pagina con la que se presenta el producto a un local.

Se sirve en / (sin sesion) y en /landing. El video sale de site/demo.mp4
(se regenera con: node tools/render_demo.mjs). La tipografia de titulos es
Bricolage Grotesque (licencia OFL), alojada en site/fonts.
"""
import html
import os
import re
from urllib.parse import quote

# Datos de contacto. Se pueden fijar aqui o con variables de entorno.
# Mientras esten vacios, la seccion de contacto remite al asesor que hace la visita.
WHATSAPP = os.environ.get("NFC_WHATSAPP", "")   # numero con codigo de pais, solo digitos: 573001234567
EMAIL = os.environ.get("NFC_EMAIL", "")
WHATSAPP_TEXT = "Hola, quiero una demostración de NFC Tap para mi local."

WAVE = ('<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8.5 15.5a5 5 0 0 1 0-7"/>'
        '<path d="M12 18a8.5 8.5 0 0 0 0-12"/><path d="M15.5 20.5a12 12 0 0 0 0-17"/></svg>')
ICONS = {
    "check": '<path d="M5 12.5l4.5 4.5L19 7.5"/>',
    "x": '<path d="M7 7l10 10M17 7L7 17"/>',
    "play": '<path d="M8 5.5v13l11-6.5z"/>',
}


def e(text):
    return html.escape(str(text), quote=True)


def ic(name):
    return f'<svg class="ic" viewBox="0 0 24 24" aria-hidden="true">{ICONS[name]}</svg>'


CSS = """
@font-face{font-family:"Bricolage Grotesque";font-style:normal;font-weight:200 800;font-display:swap;src:url("/fonts/bricolage-grotesque-latin-ext.woff2") format("woff2");unicode-range:U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+0304,U+0308,U+0329,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF}
@font-face{font-family:"Bricolage Grotesque";font-style:normal;font-weight:200 800;font-display:swap;src:url("/fonts/bricolage-grotesque-latin.woff2") format("woff2");unicode-range:U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD}
:root{--bg:#f4f4f1;--surface:#fff;--ink:#14161c;--mut:#5d616f;--line:#dedcd6;--acc:#f2591a;--btn:#c4420d;--btn-h:#a8380a;
--dmut:#b3b6c2;--bad:#b3261e;--ease:cubic-bezier(0.23,1,0.32,1);--w:1160px;
--display:"Bricolage Grotesque","Segoe UI Variable Display","Segoe UI",system-ui,sans-serif}
*{box-sizing:border-box}
html{scroll-behavior:smooth;-webkit-text-size-adjust:100%}
body{margin:0;background:var(--bg);color:var(--ink);font:17px/1.55 "Segoe UI Variable Text","Segoe UI",system-ui,-apple-system,Roboto,sans-serif;-webkit-font-smoothing:antialiased}
::selection{background:var(--acc);color:var(--ink)}
h1,h2,h3,p{margin:0}
h1,h2{font-family:var(--display);text-wrap:balance}
h1{font-size:clamp(34px,4.7vw,62px);line-height:1.03;letter-spacing:-.028em;font-weight:700}
h2{font-size:clamp(29px,3.5vw,46px);line-height:1.08;letter-spacing:-.025em;font-weight:700}
h3{font-size:19px;line-height:1.3;letter-spacing:-.01em;font-weight:650}
a{color:inherit;text-underline-offset:3px}
em{font-style:normal;color:var(--acc)}
.light em{color:var(--btn)}
.wrap{max-width:var(--w);margin:0 auto;padding:0 24px}
.ic{width:22px;height:22px;flex:none;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.lead{font-size:clamp(18px,1.7vw,21px);color:var(--mut);max-width:58ch;margin-top:18px}
.dark .lead{color:var(--dmut)}
section{padding:clamp(64px,9vw,116px) 0}
section.tight{padding-top:0}
.dark{background:var(--ink);color:#fff}
.head{max-width:780px;margin-bottom:clamp(32px,4vw,52px)}
.btn{display:inline-flex;align-items:center;justify-content:center;gap:10px;height:52px;padding:0 24px;border-radius:14px;font:inherit;font-weight:650;text-decoration:none;white-space:nowrap;cursor:pointer;border:1.5px solid transparent;transition:transform 160ms var(--ease),background-color 160ms ease,border-color 160ms ease}
.btn:active{transform:scale(.97)}
.btn.pri{background:var(--btn);color:#fff}
.btn.ghost{border-color:#4a4e5c;color:#fff}
.btn.sm{height:44px;padding:0 16px;border-radius:11px;font-size:15px}
a:focus-visible,.btn:focus-visible,summary:focus-visible,video:focus-visible{outline:2.5px solid var(--acc);outline-offset:3px}

/* cabecera */
.top{position:sticky;top:0;z-index:20;background:var(--ink);color:#fff;border-bottom:1px solid #262932}
.top .wrap{display:flex;align-items:center;gap:28px;height:66px}
.brand{display:flex;align-items:center;gap:11px;font-family:var(--display);font-weight:700;font-size:19px;text-decoration:none}
.logo{width:36px;height:36px;border-radius:10px;background:var(--acc);display:grid;place-items:center}
.logo svg{width:20px;height:20px;fill:none;stroke:var(--ink);stroke-width:2.2;stroke-linecap:round}
.top nav{display:flex;gap:26px;margin-left:auto;font-size:15.5px}
.top nav a{text-decoration:none;color:var(--dmut);font-weight:550;transition:color 150ms ease}
.top .r{display:flex;gap:10px;align-items:center}
@media(max-width:900px){.top nav{display:none}.top .r{margin-left:auto}}
@media(max-width:480px){.top .login{display:none}}

/* portada */
.hero{padding:clamp(44px,6.5vw,88px) 0 clamp(56px,8vw,104px);overflow:hidden}
.hero .wrap{display:grid;grid-template-columns:minmax(0,1.35fr) minmax(0,.65fr);gap:40px;align-items:center}
.hero .cta{display:flex;gap:12px;flex-wrap:wrap;margin-top:34px}
.facts{display:flex;gap:10px 26px;flex-wrap:wrap;margin:30px 0 0;padding:0;list-style:none;color:var(--dmut);font-size:15.5px}
.facts li{display:flex;align-items:center;gap:8px}
.facts .ic{width:18px;height:18px;color:var(--acc)}
.scene{position:relative;height:520px;max-width:380px;margin:0 auto;width:100%}
.ph{position:absolute;right:0;top:0;width:250px;height:510px;border-radius:40px;border:8px solid #3a3e4b;background:#fff;color:var(--ink);padding:30px 16px 0;text-align:center;box-shadow:0 30px 60px rgba(0,0,0,.5);overflow:hidden}
.ph .av{width:60px;height:60px;border-radius:18px;background:#0f766e;color:#fff;display:grid;place-items:center;font-weight:700;font-size:25px;margin:0 auto 10px}
.ph b{display:block;font-size:19px}.ph small{display:block;color:#5d616f;font-size:12.5px;margin:2px 0 16px}
.ph span{display:flex;align-items:center;justify-content:center;height:40px;border-radius:12px;border:1.5px solid #dcdbd6;font-weight:600;font-size:13.5px;margin-bottom:8px}
.ph span.m{background:#0f766e;border-color:#0f766e;color:#fff}
.tag{position:absolute;left:-84px;bottom:6px;width:230px;height:150px;border-radius:20px;background:linear-gradient(140deg,#c9460f,#a33308);padding:20px;box-shadow:0 24px 44px rgba(0,0,0,.45);transform:rotate(-5deg)}
.tag svg{width:34px;height:34px;fill:none;stroke:#fff;stroke-width:2;stroke-linecap:round}
.tag b{display:block;font-family:var(--display);font-size:22px;line-height:1.12;margin-top:14px}.tag small{font-size:13px}
.ring{position:absolute;left:-69px;bottom:-19px;width:200px;height:200px;border-radius:50%;border:2.5px solid var(--acc);opacity:0;animation:ring 2.8s var(--ease) infinite}
.ring+.ring{animation-delay:.9s}
@keyframes ring{0%{transform:scale(.5);opacity:.8}100%{transform:scale(1.9);opacity:0}}
@media(max-width:900px){.hero .wrap{grid-template-columns:1fr}.scene{height:470px;margin-top:8px}.tag{left:0}.ring{left:15px}.ph{transform:scale(.9);transform-origin:top right}}

/* el problema */
.prob{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:clamp(28px,6vw,88px);align-items:start}
.rows{list-style:none;margin:0;padding:0}
.rows li{padding:20px 0;border-top:1px solid var(--line);color:var(--mut)}
.rows li:last-child{border-bottom:1px solid var(--line)}
.rows b{display:block;color:var(--ink);font-size:19px;font-weight:650;margin-bottom:4px}
.prob h2,.where h2{font-size:clamp(27px,3vw,38px)}
@media(max-width:860px){.prob{grid-template-columns:1fr}}

/* como funciona + video */
.how{display:grid;grid-template-columns:minmax(0,.34fr) minmax(0,.66fr);gap:clamp(28px,4vw,56px);align-items:center}
.steps{list-style:none;margin:0;padding:0;counter-reset:s;display:grid;gap:30px}
.steps li{counter-increment:s;display:grid;grid-template-columns:auto 1fr;gap:4px 18px}
.steps li::before{content:counter(s);grid-row:span 2;font-family:var(--display);font-weight:700;font-size:44px;line-height:.95;color:var(--acc)}
.steps p{color:var(--dmut);font-size:16px}
.video{border-radius:20px;overflow:hidden;background:#0b0c10;border:1px solid #2a2d38;aspect-ratio:16/9}
.video video,.video iframe{display:block;width:100%;height:100%;border:0}
.vnote{color:var(--dmut);font-size:14.5px;margin-top:14px}
@media(max-width:960px){.how{grid-template-columns:1fr}.how .steps{order:2}}

/* diferencia */
.vs{display:grid;grid-template-columns:minmax(0,.85fr) minmax(0,1.15fr);gap:20px}
.vs>div{border-radius:22px;padding:clamp(24px,3vw,36px)}
.vs .a{border:1px solid var(--line)}
.vs .b{background:var(--ink);color:#fff}
.vs h3{margin-bottom:18px}
.vs .b h3{font-family:var(--display);font-size:26px;font-weight:700}
.vs ul{list-style:none;padding:0;margin:0;display:grid;gap:14px}
.vs li{display:flex;gap:12px;align-items:flex-start}
.vs .ic{margin-top:2px}
.vs .a .ic{color:var(--bad)}.vs .b .ic{color:var(--acc)}
.vs .a li{color:var(--mut)}
.vs .b li{font-size:18.5px}
@media(max-width:760px){.vs{grid-template-columns:1fr}}
.specs{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:0 clamp(28px,5vw,72px);margin:0}
.specs div{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.2fr);gap:16px;padding:20px 0;border-top:1px solid var(--line)}
.specs dt{font-weight:650}
.specs dd{margin:0;color:var(--mut);font-size:16px}
@media(max-width:860px){.specs{grid-template-columns:1fr}}
@media(max-width:480px){.specs div{grid-template-columns:1fr;gap:4px}}

.shot{border-radius:20px;border:1px solid var(--line);box-shadow:0 24px 60px rgba(20,22,28,.13);overflow:hidden;background:var(--surface)}
.shot img{display:block;width:100%;height:auto}
.where{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:clamp(28px,6vw,88px);align-items:center}
.chips{display:flex;flex-wrap:wrap;gap:10px}
.chips span{padding:10px 18px;border-radius:99px;background:var(--surface);border:1px solid var(--line);font-weight:600;font-size:16px}
@media(max-width:860px){.where{grid-template-columns:1fr}}
.faq{max-width:820px}
details{border-bottom:1px solid var(--line)}
details:first-of-type{border-top:1px solid var(--line)}
summary{cursor:pointer;list-style:none;padding:20px 0;font-weight:650;font-size:18.5px;display:flex;justify-content:space-between;gap:16px;align-items:center}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";font-size:26px;font-weight:400;color:var(--btn);line-height:1;flex:none;transition:transform 200ms var(--ease)}
details[open] summary::after{transform:rotate(45deg)}
details p{color:var(--mut);padding:0 40px 22px 0;max-width:68ch}
.final h2{max-width:20ch}
.final .cta{display:flex;gap:12px;flex-wrap:wrap;margin-top:34px}
.final .ask{margin-top:28px;font-size:20px;font-weight:650;max-width:44ch}
footer{background:var(--ink);color:var(--dmut);border-top:1px solid #262932;padding:26px 0;font-size:14.5px}
footer .wrap{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
@media(hover:hover) and (pointer:fine){.btn.pri:hover{background:var(--btn-h)}.btn.ghost:hover{border-color:#fff}.top nav a:hover{color:#fff}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}.ring{animation:none}.btn,summary::after{transition:none}.btn:active{transform:none}}
"""

STEPS = [
    ("El cliente acerca su teléfono", "A la tarjeta o al sticker de la mesa, la caja o la puerta. No instala nada."),
    ("Se abre tu página", "Con tu logo, tu color y los botones que elijas."),
    ("Tú ves el resultado", "Cada toque y cada clic quedan en tu panel."),
]
SPECS = [
    ("Sin app", "Funciona con el navegador del teléfono, en iPhone y en Android."),
    ("Todos tus enlaces", "Reseña en Google, menú, Instagram, Facebook, TikTok, WhatsApp, llamada y cómo llegar."),
    ("Tu marca", "Tu logo, tu nombre y tu color en la página que ve el cliente."),
    ("Tres formas de abrir", "Página con botones, directo a la reseña de Google o directo a tu sitio web."),
    ("Estadísticas", "Toques por día, clics por botón y aviso si una tarjeta lleva días sin uso."),
    ("QR de respaldo", "Cada tarjeta tiene su código QR para los teléfonos sin NFC."),
]
COMMON = ["El enlace queda fijo: si cambia, hay que volver a grabarla o reemplazarla.",
          "Lleva a un solo sitio.", "No sabes si alguien la usó.", "Se ve igual para cualquier negocio."]
OURS = ["Cambias lo que abre desde tu panel, las veces que quieras.",
        "Abre una página con todos los botones que necesites.", "Ves toques y clics por día y por botón.",
        "Lleva tu logo, tu nombre y tu color."]
PLACES = ["Restaurantes", "Cafeterías", "Bares", "Panaderías", "Barberías y salones", "Hoteles y hostales", "Tiendas", "Consultorios"]
FAQ = [
    ("¿Mis clientes tienen que instalar una app?",
     "No. Al acercar el teléfono se abre una página en el navegador. Funciona en iPhone y en Android."),
    ("¿Qué pasa si quiero cambiar el menú o el enlace?",
     "Lo cambias en tu panel y queda aplicado en el momento. La tarjeta no se vuelve a grabar ni se reemplaza."),
    ("¿Y si el teléfono del cliente no tiene NFC?",
     "Cada tarjeta tiene también un código QR que abre la misma página con la cámara."),
    ("¿Puedo hacer que la tarjeta abra directamente la reseña de Google?",
     "Sí. Puedes elegir entre abrir tu página con todos los botones, ir directo a la ventana de reseña o ir directo a tu sitio web."),
    ("¿Puedo dar algo a cambio de las reseñas?",
     "No lo recomendamos: Google no permite ofrecer incentivos por reseñas ni pedirlas solo a los clientes contentos. "
     "La tarjeta ayuda de otra forma: le quita los pasos al cliente que ya quería opinar."),
    ("¿Dónde se ponen las tarjetas?",
     "En las mesas, en la caja, en la carta o en la puerta. Para superficies metálicas se usan stickers especiales (antimetal)."),
    ("¿Cómo sé si se están usando?",
     "Tu panel muestra los toques de hoy y de los últimos días, los clics por botón y avisa si una tarjeta lleva días sin uso."),
]


def contact_buttons():
    """Botones de contacto segun lo que este configurado."""
    out = ""
    digits = re.sub(r"\D", "", WHATSAPP)
    if digits:
        out += (f'<a class="btn pri" href="https://wa.me/{digits}?text={quote(WHATSAPP_TEXT)}" '
                f'target="_blank" rel="noopener">Escríbenos por WhatsApp</a>')
    if EMAIL:
        out += f'<a class="btn ghost" href="mailto:{e(EMAIL)}">{e(EMAIL)}</a>'
    return out


def landing_page(has_video=True, has_shot=True):
    steps = "".join(f"<li><h3>{e(t)}</h3><p>{e(d)}</p></li>" for t, d in STEPS)
    specs = "".join(f"<div><dt>{e(t)}</dt><dd>{e(d)}</dd></div>" for t, d in SPECS)
    common = "".join(f'<li>{ic("x")}<span>{e(t)}</span></li>' for t in COMMON)
    ours = "".join(f'<li>{ic("check")}<span>{e(t)}</span></li>' for t in OURS)
    places = "".join(f"<span>{e(p)}</span>" for p in PLACES)
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in FAQ)
    buttons = contact_buttons()
    contact = (f'<div class="cta">{buttons}</div>' if buttons else
               '<p class="ask">Pídesela al asesor que te está visitando: la configura contigo en el momento.</p>')
    video = ("""<video controls playsinline preload="metadata" poster="/media/demo-poster.jpg"
        aria-label="Video de demostración de NFC Tap, 28 segundos, sin sonido"><source src="/media/demo.mp4" type="video/mp4"></video>"""
             if has_video else '<iframe src="/demo" title="Demostración animada de NFC Tap" loading="lazy"></iframe>')
    shot = ("""<div class="shot"><img src="/media/panel.jpg" width="1440" height="860" loading="lazy"
      alt="Panel de NFC Tap con los toques del día, la gráfica de los últimos 14 días, los botones más usados y la lista de restaurantes"></div>"""
            if has_shot else "")
    return f"""<!doctype html><html lang="es"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>NFC Tap · Tarjetas NFC para restaurantes y locales</title>
<meta name="description" content="Tarjetas y stickers NFC para tu local: el cliente acerca el teléfono y abre tu reseña de Google, tu menú y tus redes. Sin app, y cambias lo que abre cuando quieras.">
<meta name="theme-color" content="#14161c">
<link rel="preload" href="/fonts/bricolage-grotesque-latin.woff2" as="font" type="font/woff2" crossorigin>
<style>{CSS}</style></head><body>
<header class="top"><div class="wrap">
  <a class="brand" href="#inicio"><span class="logo">{WAVE}</span>NFC Tap</a>
  <nav aria-label="Secciones"><a href="#como">Cómo funciona</a><a href="#ventajas">Ventajas</a><a href="#panel">Panel</a><a href="#preguntas">Preguntas</a></nav>
  <div class="r"><a class="btn ghost sm login" href="/login">Entrar</a><a class="btn pri sm" href="#contacto">Pedir demostración</a></div>
</div></header>
<main id="inicio">
<section class="hero dark"><div class="wrap">
  <div>
    <h1>Un toque y tu cliente ya está <em>dejando su reseña.</em></h1>
    <p class="lead">Una tarjeta NFC en tu mesa o en tu caja. El cliente acerca el teléfono y se abre tu página con la reseña de Google, el menú y tus redes.</p>
    <div class="cta"><a class="btn pri" href="#como">{ic('play')}Ver la demo</a><a class="btn ghost" href="#contacto">Pedir demostración</a></div>
    <ul class="facts"><li>{ic('check')}Sin app</li><li>{ic('check')}iPhone y Android</li><li>{ic('check')}Sin regrabar la tarjeta</li></ul>
  </div>
  <div class="scene" aria-hidden="true">
    <div class="ring"></div><div class="ring"></div>
    <div class="tag">{WAVE}<b>Acerca tu teléfono</b><small>y cuéntanos cómo te fue</small></div>
    <div class="ph"><div class="av">P</div><b>La Parrilla</b><small>Gracias por visitarnos</small>
      <span class="m">Déjanos tu reseña en Google</span><span>Ver el menú</span><span>Instagram</span><span>WhatsApp</span><span>Cómo llegar</span></div>
  </div>
</div></section>

<section class="light"><div class="wrap prob">
  <h2>Tu cliente sale contento, pero la reseña nunca llega.</h2>
  <ul class="rows">
    <li><b>Son demasiados pasos</b>Buscar el local en Google, encontrar dónde opinar, escribir. Casi nadie lo hace al llegar a casa.</li>
    <li><b>El menú y las redes están regados</b>Un QR para la carta, otro para Instagram, el WhatsApp en un papel. El cliente no sabe cuál usar.</li>
    <li><b>No sabes qué funciona</b>Un cartel o un QR impreso no te dicen cuánta gente los usó ni qué fue a buscar.</li>
  </ul>
</div></section>

<section id="como" class="dark"><div class="wrap">
  <div class="head"><h2>Míralo funcionar en 28 segundos.</h2></div>
  <div class="how">
    <ol class="steps">{steps}</ol>
    <div><div class="video">{video}</div>
      <p class="vnote">Demostración ilustrativa, sin sonido. El local y las cifras del video son de ejemplo.</p></div>
  </div>
</div></section>

<section id="ventajas" class="light"><div class="wrap">
  <div class="head"><h2>La tarjeta se graba una vez. <em>Lo demás lo cambias tú.</em></h2>
    <p class="lead">Una tarjeta NFC común guarda un enlace fijo. La nuestra apunta a una página que tú controlas.</p></div>
  <div class="vs">
    <div class="a"><h3>Una tarjeta NFC común</h3><ul>{common}</ul></div>
    <div class="b"><h3>Con NFC Tap</h3><ul>{ours}</ul></div>
  </div>
</div></section>

<section class="tight"><div class="wrap">
  <div class="head"><h2>Lo que incluye.</h2></div>
  <dl class="specs">{specs}</dl>
</div></section>

<section id="panel" class="tight"><div class="wrap">
  <div class="head"><h2>Todo lo que pasa con tus tarjetas, en una pantalla.</h2>
    <p class="lead">Entras con tu usuario desde el computador o el teléfono. Ves los toques, editas tus botones y cambias tu logo y tu color.</p></div>
  {shot}
</div></section>

<section class="tight"><div class="wrap where">
  <div><h2>Sirve donde haya una mesa o un mostrador.</h2>
    <p class="lead">Tarjetas para la mesa y la caja, y stickers para la carta, la puerta o la vitrina.</p></div>
  <div class="chips">{places}</div>
</div></section>

<section id="preguntas" class="tight"><div class="wrap">
  <div class="head"><h2>Lo que suelen preguntarnos.</h2></div>
  <div class="faq">{faq}</div>
</div></section>

<section id="contacto" class="dark final"><div class="wrap">
  <h2>Pide tu demostración y pruébalo con tu propio teléfono.</h2>
  <p class="lead">Te mostramos la tarjeta funcionando en tu local y dejamos tu página lista con tu logo y tus enlaces.</p>
  {contact}
</div></section>
</main>
<footer><div class="wrap"><span>NFC Tap · Tarjetas NFC para restaurantes y locales</span><a href="/login">Entrar al panel</a></div></footer>
</body></html>"""
