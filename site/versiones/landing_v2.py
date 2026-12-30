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
em{font-style:normal;color:var(--btn)}
.dark em{color:var(--acc)}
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

/* portada: el telefono se puede tocar */
.hero{padding:clamp(40px,6vw,80px) 0 clamp(56px,7vw,96px);overflow:hidden}
.hero h1{font-size:clamp(38px,6.2vw,88px);line-height:1;max-width:17ch}
.hero .row{display:grid;grid-template-columns:minmax(0,.36fr) minmax(0,.64fr);gap:40px;align-items:center;margin-top:clamp(28px,4vw,56px)}
.hero .lead{margin-top:0}
.hero .cta{display:flex;gap:12px;flex-wrap:wrap;margin-top:30px}
.facts{display:flex;gap:10px 26px;flex-wrap:wrap;margin:28px 0 0;padding:0;list-style:none;color:var(--dmut);font-size:15.5px}
.facts li{display:flex;align-items:center;gap:8px}
.facts .ic{width:18px;height:18px;color:var(--acc)}
.stage{display:flex;align-items:center;justify-content:flex-end;gap:18px}
.tag{position:relative;z-index:2;flex:none;width:196px;height:136px;margin-right:-40px;border:0;border-radius:20px;background:linear-gradient(140deg,#c9460f,#a33308);color:#fff;padding:18px;text-align:left;font:inherit;cursor:pointer;box-shadow:0 24px 44px rgba(0,0,0,.45);transform:rotate(-5deg);transition:transform 160ms var(--ease)}
.tag:active{transform:rotate(-5deg) scale(.97)}
.tag svg{width:32px;height:32px;fill:none;stroke:#fff;stroke-width:2;stroke-linecap:round}
.tag b{display:block;font-family:var(--display);font-size:22px;line-height:1.1;margin-top:10px}.tag small{font-size:14px}
.ring{position:absolute;left:50%;top:50%;width:190px;height:190px;margin:-95px 0 0 -95px;border-radius:50%;border:2.5px solid var(--acc);opacity:0;pointer-events:none;animation:ring 2.8s var(--ease) infinite}
.ring+.ring{animation-delay:.9s}
.used .ring{animation:none}
@keyframes ring{0%{transform:scale(.5);opacity:.8}100%{transform:scale(1.9);opacity:0}}
.ph{--c:#0f766e;position:relative;flex:none;width:244px;height:500px;border-radius:38px;border:8px solid #3a3e4b;background:#fff;color:var(--ink);overflow:hidden;box-shadow:0 30px 60px rgba(0,0,0,.5)}
.light .ph{box-shadow:0 24px 50px rgba(20,22,28,.22);border-color:var(--ink)}
.ph .scr{height:100%;padding:24px 14px 16px;text-align:center}
.ph .av{width:56px;height:56px;border-radius:17px;background:var(--c);color:#fff;display:grid;place-items:center;font-weight:700;font-size:23px;margin:0 auto 9px;transition:background-color 200ms ease}
.ph .nm{display:block;font-size:18px;font-weight:700;overflow-wrap:anywhere;line-height:1.2}
.ph .tg{display:block;color:#5d616f;font-size:14px;margin:2px 0 14px}
.pb{display:flex;align-items:center;justify-content:center;width:100%;height:38px;border-radius:12px;border:1.5px solid #dcdbd6;background:#fff;color:var(--ink);font:600 14px/1 inherit;font-family:inherit;margin-bottom:7px;cursor:pointer;transition:transform 160ms var(--ease),background-color 200ms ease,border-color 200ms ease}
.pb:active{transform:scale(.97)}
.pb.m{background:var(--c);border-color:var(--c);color:#fff}
.pt{position:absolute;left:10px;right:10px;bottom:12px;background:var(--ink);color:#fff;border-radius:12px;padding:10px 12px;font-size:14px;line-height:1.35;text-align:left;opacity:0;transform:translateY(8px);pointer-events:none;transition:opacity 200ms var(--ease),transform 200ms var(--ease)}
.pt.on{opacity:1;transform:none}
.mini{flex:none;width:240px;background:#1d2029;border:1px solid #2e323d;border-radius:18px;padding:16px}
.mh{display:flex;justify-content:space-between;align-items:center;font-weight:650;font-size:14.5px}
.mh span{font-size:13px;color:var(--dmut);border:1px solid #3a3e4b;border-radius:99px;padding:2px 9px;font-weight:500}
.mk{display:grid;grid-template-columns:1fr 1fr;gap:8px;margin:12px 0 14px}
.mk div{background:var(--ink);border-radius:12px;padding:10px 12px}
.mk span{display:block;font-size:14px;color:var(--dmut)}
.mk b{font-family:var(--display);font-size:32px;line-height:1.1;font-variant-numeric:tabular-nums}
.ml{list-style:none;margin:0;padding:0;display:grid;gap:10px;font-size:14px}
.ml div{display:flex;justify-content:space-between;gap:8px}
.ml b{font-variant-numeric:tabular-nums}
.ml i{display:block;height:5px;border-radius:9px;background:#2e323d;margin-top:4px;overflow:hidden}
.ml u{display:block;height:100%;border-radius:9px;background:var(--acc);transform:scaleX(0);transform-origin:left;transition:transform 300ms var(--ease)}
.mmsg{font-size:14px;color:var(--dmut);margin-top:14px;min-height:38px}
@media(max-width:1080px){.hero .row{grid-template-columns:1fr}.stage{justify-content:flex-start}}
@media(max-width:700px){.stage{flex-direction:column;align-items:stretch;gap:14px}.tag,.tag:active{transform:none}.tag{width:100%;height:auto;margin:0;display:grid;grid-template-columns:auto 1fr;gap:0 14px;align-items:center}.tag svg{grid-row:span 2}.tag b{margin:0}.ph{align-self:center}.mini{width:100%}}

/* arma la tuya */
.build{display:grid;grid-template-columns:minmax(0,1fr) auto;gap:clamp(28px,6vw,88px);align-items:start}
.bform{display:grid;gap:28px}
fieldset{border:0;margin:0;padding:0;min-width:0}
.bform .t,.bform legend{display:block;font-weight:650;font-size:15.5px;margin-bottom:10px;padding:0}
.bform input[type=text]{width:100%;max-width:440px;height:52px;border-radius:12px;border:1.5px solid #8f8d86;padding:0 14px;font:inherit;background:#fff;color:var(--ink)}
.bform input[type=text]:focus-visible{outline:2.5px solid var(--acc);outline-offset:2px}
.sws{display:flex;gap:14px;flex-wrap:wrap}
.sws label{position:relative;width:44px;height:44px;border-radius:50%;background:var(--c);cursor:pointer}
.sws input,.chks input{position:absolute;inset:0;width:100%;height:100%;opacity:0;margin:0;cursor:pointer}
.sws label:has(input:checked){outline:3px solid var(--ink);outline-offset:3px}
.sws label:has(input:focus-visible),.chks label:has(input:focus-visible){outline:3px solid var(--acc);outline-offset:3px}
.chks{display:flex;flex-wrap:wrap;gap:10px}
.chks label{position:relative;display:inline-flex;align-items:center;height:46px;padding:0 18px;border-radius:99px;border:1.5px solid #8f8d86;background:#fff;font-weight:600;font-size:15.5px;cursor:pointer;transition:background-color 150ms ease,color 150ms ease,border-color 150ms ease}
.chks label:has(input:checked){background:var(--ink);border-color:var(--ink);color:#fff}
.bgo{display:flex;gap:16px;align-items:center;flex-wrap:wrap}
.bnote{color:var(--mut);font-size:14.5px}
.build .ph{position:sticky;top:90px}
@media(max-width:820px){.build{grid-template-columns:1fr}.build .ph{position:relative;top:0;margin:0 auto}}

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
.final h2{max-width:27ch}
.final .cta{display:flex;gap:12px;flex-wrap:wrap;margin-top:34px}
.final .ask{margin-top:28px;font-size:20px;font-weight:650;max-width:44ch}
footer{background:var(--ink);color:var(--dmut);border-top:1px solid #262932;padding:26px 0;font-size:14.5px}
footer .wrap{display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap}
@media(hover:hover) and (pointer:fine){.btn.pri:hover{background:var(--btn-h)}.btn.ghost:hover{border-color:#fff}.top nav a:hover{color:#fff}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}.ring{animation:none}.btn,.pb,.tag,.ml u,summary::after{transition:none}.btn:active,.pb:active{transform:none}.tag:active{transform:rotate(-5deg)}.pt{transition:opacity 200ms ease;transform:none}}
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


COLORS = [("#0f766e", "Verde"), ("#1d4ed8", "Azul"), ("#7c3aed", "Morado"), ("#be123c", "Rojo"), ("#b45309", "Ámbar"), ("#111827", "Negro")]
KINDS = [("review", "Reseña en Google", True), ("menu", "Menú", True), ("instagram", "Instagram", True), ("whatsapp", "WhatsApp", True),
         ("maps", "Cómo llegar", True), ("phone", "Llamar", False), ("facebook", "Facebook", False), ("tiktok", "TikTok", False)]

JS = r"""
(function () {
  var K = {
    review: ['Déjanos tu reseña en Google', 'Reseña en Google', 'Se abre la ventana de reseña de tu local en Google.'],
    menu: ['Ver el menú', 'Menú', 'Se abre tu menú.'],
    instagram: ['Instagram', 'Instagram', 'Se abre tu perfil de Instagram.'],
    whatsapp: ['WhatsApp', 'WhatsApp', 'Se abre un chat de WhatsApp con tu local.'],
    maps: ['Cómo llegar', 'Cómo llegar', 'Se abre la ruta hasta tu local.'],
    phone: ['Llamar', 'Llamar', 'Se inicia una llamada a tu local.'],
    facebook: ['Facebook', 'Facebook', 'Se abre tu página de Facebook.'],
    tiktok: ['TikTok', 'TikTok', 'Se abre tu perfil de TikTok.']
  };
  var ORDER = ['review', 'menu', 'instagram', 'whatsapp', 'maps', 'phone', 'facebook', 'tiktok'];
  var st = { name: 'La Parrilla', color: '#0f766e', kinds: ['review', 'menu', 'instagram', 'whatsapp', 'maps'], taps: 0, clicks: {} };
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (id) { return document.getElementById(id); };
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }

  function drawPhones() {
    document.querySelectorAll('[data-phone]').forEach(function (ph) {
      var scr = el('div', 'scr'), name = st.name.trim() || 'Tu local';
      ph.style.setProperty('--c', st.color);
      scr.appendChild(el('div', 'av', name.charAt(0).toUpperCase()));
      scr.appendChild(el('span', 'nm', name));
      scr.appendChild(el('span', 'tg', 'Gracias por visitarnos'));
      st.kinds.forEach(function (k, i) { var b = el('button', i ? 'pb' : 'pb m', K[k][0]); b.type = 'button'; b.dataset.k = k; scr.appendChild(b); });
      if (!st.kinds.length) scr.appendChild(el('span', 'tg', 'Elige al menos un botón.'));
      var toast = el('div', 'pt'); toast.setAttribute('role', 'status');
      ph.replaceChildren(scr, toast);
    });
  }
  function drawPanel() {
    var total = 0, peak = 0;
    st.kinds.forEach(function (k) { var c = st.clicks[k] || 0; total += c; if (c > peak) peak = c; });
    $('mT').textContent = st.taps; $('mC').textContent = total;
    var list = $('mL'), rows = [];
    st.kinds.forEach(function (k) {
      var li = el('li'), top = el('div'), bar = el('i'), fill = el('u'), c = st.clicks[k] || 0;
      top.appendChild(el('span', '', K[k][1])); top.appendChild(el('b', '', c));
      var old = list.querySelector('[data-row="' + k + '"] u');
      fill.style.transform = old ? old.style.transform : 'scaleX(0)';
      bar.appendChild(fill); li.dataset.row = k; li.appendChild(top); li.appendChild(bar); rows.push([li, fill, peak ? c / peak : 0]);
    });
    list.replaceChildren.apply(list, rows.map(function (r) { return r[0]; }));
    requestAnimationFrame(function () { rows.forEach(function (r) { r[1].style.transform = 'scaleX(' + r[2] + ')'; }); });
  }
  function say(text) { $('mMsg').textContent = text; }
  var timers = new WeakMap();
  function toast(ph, text) {
    var t = ph.querySelector('.pt'); t.textContent = text; t.classList.add('on');
    clearTimeout(timers.get(ph)); timers.set(ph, setTimeout(function () { t.classList.remove('on'); }, 2600));
  }

  $('tapcard').addEventListener('click', function () {
    var stage = $('stage'); stage.classList.add('used'); st.taps++; drawPanel();
    say('Un toque más en tu panel. Ahora toca un botón del teléfono.');
    if (calm) return;
    stage.querySelectorAll('.ring').forEach(function (r, i) {
      r.animate([{ transform: 'scale(.5)', opacity: .9 }, { transform: 'scale(2)', opacity: 0 }], { duration: 900, delay: i * 160, easing: 'cubic-bezier(0.23,1,0.32,1)' }); });
    stage.querySelector('.ph .scr').animate([{ opacity: 0, transform: 'translateY(14px)' }, { opacity: 1, transform: 'none' }],
      { duration: 280, delay: 120, easing: 'cubic-bezier(0.23,1,0.32,1)', fill: 'backwards' });
  });
  document.addEventListener('click', function (ev) {
    var b = ev.target.closest('[data-k]'); if (!b) return;
    var k = b.dataset.k; st.clicks[k] = (st.clicks[k] || 0) + 1;
    toast(b.closest('[data-phone]'), K[k][2]); drawPanel();
    say('Tu cliente abrió «' + K[k][1] + '». Así lo verías en tu panel.');
  });

  // arma la tuya
  var form = $('bform');
  function readForm() {
    st.name = $('bName').value;
    var c = form.querySelector('input[name=color]:checked'); if (c) st.color = c.value;
    st.kinds = ORDER.filter(function (k) { var box = form.querySelector('input[value="' + k + '"]'); return box && box.checked; });
    drawPhones(); drawPanel();
  }
  form.addEventListener('input', readForm);
  $('bGo').addEventListener('click', function (ev) {
    var name = st.name.trim() || 'mi local', color = form.querySelector('input[name=color]:checked').dataset.name;
    var text = 'Mi página: «' + name + '», color ' + color.toLowerCase() + ', con ' +
      (st.kinds.map(function (k) { return K[k][1]; }).join(', ') || 'los botones por definir') + '.';
    var wa = this.dataset.wa;
    if (wa) { ev.preventDefault(); window.open('https://wa.me/' + wa + '?text=' + encodeURIComponent('Hola, quiero NFC Tap para mi local. ' + text), '_blank', 'noopener'); return; }
    var p = $('pedido'); p.textContent = text + ' Muéstrasela a tu asesor.'; p.hidden = false;
  });
  drawPhones(); drawPanel();
})();
"""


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
    swatches = "".join(
        f'<label style="--c:{c}"><input type="radio" name="color" value="{c}" data-name="{e(n)}" aria-label="{e(n)}"{" checked" if i == 0 else ""}></label>'
        for i, (c, n) in enumerate(COLORS))
    checks = "".join(
        f'<label><input type="checkbox" value="{k}"{" checked" if on else ""}>{e(n)}</label>' for k, n, on in KINDS)
    wa_digits = re.sub(r"\D", "", WHATSAPP)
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
  <nav aria-label="Secciones"><a href="#como">Cómo funciona</a><a href="#arma">Arma la tuya</a><a href="#ventajas">Ventajas</a><a href="#panel">Panel</a><a href="#preguntas">Preguntas</a></nav>
  <div class="r"><a class="btn ghost sm login" href="/login">Entrar</a><a class="btn pri sm" href="#contacto">Pedir demostración</a></div>
</div></header>
<main id="inicio">
<section class="hero dark"><div class="wrap">
  <h1>Un toque y tu cliente ya está <em>dejando su reseña.</em></h1>
  <div class="row">
    <div>
      <p class="lead">Una tarjeta NFC en tu mesa o en tu caja. El cliente acerca el teléfono y se abre tu página con la reseña de Google, el menú y tus redes. Sin app, en iPhone y Android.</p>
      <div class="cta"><a class="btn pri" href="#arma">Arma la tuya</a><a class="btn ghost" href="#como">{ic('play')}Ver la demo</a></div>
    </div>
    <div class="stage" id="stage">
      <button class="tag" id="tapcard" type="button"><span class="ring"></span><span class="ring"></span>{WAVE}<b>Toca la tarjeta</b><small>Así la usa tu cliente</small></button>
      <div class="ph" data-phone><div class="scr"><div class="av">P</div><span class="nm">La Parrilla</span><span class="tg">Gracias por visitarnos</span>
      <span class="pb m">Déjanos tu reseña en Google</span><span class="pb">Ver el menú</span><span class="pb">Instagram</span><span class="pb">WhatsApp</span><span class="pb">Cómo llegar</span></div></div>
      <div class="mini"><div class="mh">Tu panel<span>Simulación</span></div>
        <div class="mk"><div><span>Toques</span><b id="mT">0</b></div><div><span>Clics</span><b id="mC">0</b></div></div>
        <ul class="ml" id="mL"></ul>
        <p class="mmsg" id="mMsg" aria-live="polite">Pruébalo: toca la tarjeta naranja y luego los botones del teléfono.</p></div>
    </div>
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

<section id="arma" class="light"><div class="wrap">
  <div class="head"><h2>Arma la tuya en un minuto.</h2>
    <p class="lead">Escribe el nombre de tu local, elige tu color y los botones. Así la verían tus clientes.</p></div>
  <div class="build">
    <form class="bform" id="bform" onsubmit="return false">
      <div><label class="t" for="bName">Nombre de tu local</label><input type="text" id="bName" maxlength="28" value="La Parrilla" autocomplete="off"></div>
      <fieldset><legend>Tu color</legend><div class="sws">{swatches}</div></fieldset>
      <fieldset><legend>Tus botones</legend><div class="chks">{checks}</div></fieldset>
      <div class="bgo"><a class="btn pri" id="bGo" href="#contacto" data-wa="{wa_digits}">Quiero esta página</a>
        <span class="bnote">Es una vista previa: aquí no se guarda nada.</span></div>
    </form>
    <div class="ph" data-phone><div class="scr"><div class="av">P</div><span class="nm">La Parrilla</span><span class="tg">Gracias por visitarnos</span>
      <span class="pb m">Déjanos tu reseña en Google</span><span class="pb">Ver el menú</span><span class="pb">Instagram</span><span class="pb">WhatsApp</span><span class="pb">Cómo llegar</span></div></div>
  </div>
</div></section>

<section id="ventajas" class="tight"><div class="wrap">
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
  <p class="ask" id="pedido" hidden></p>
  {contact}
</div></section>
</main>
<footer><div class="wrap"><span>NFC Tap · Tarjetas NFC para restaurantes y locales</span><a href="/login">Entrar al panel</a></div></footer>
<script>{JS}</script>
</body></html>"""
