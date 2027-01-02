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
    "phone": '<rect x="7" y="3" width="10" height="18" rx="2.5"/><path d="M11 18h2"/>',
    "qr": '<rect x="4" y="4" width="6" height="6" rx="1"/><rect x="14" y="4" width="6" height="6" rx="1"/><rect x="4" y="14" width="6" height="6" rx="1"/><path d="M14 14h2v2M20 14v2M14 20h2M18 18h2v2"/>',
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

/* cabecera flotante con indicador de seccion */
section[id]{scroll-margin-top:88px}
.top{position:sticky;top:0;z-index:30;height:0}
.bar{position:relative;top:12px;max-width:calc(var(--w) - 48px);margin:0 auto;height:62px;display:flex;align-items:center;gap:18px;padding:0 9px 0 14px;background:#1d2029;border:1px solid #363a4b;border-radius:20px;color:#fff;box-shadow:0 12px 30px rgba(10,11,15,.3)}
@media(max-width:1210px){.bar{margin:0 16px}}
.brand{display:flex;align-items:center;gap:11px;font-family:var(--display);font-weight:700;font-size:19px;text-decoration:none;color:#fff}
.logo{width:36px;height:36px;border-radius:11px;background:var(--acc);display:grid;place-items:center;flex:none}
.logo svg{width:20px;height:20px;fill:none;stroke:var(--ink);stroke-width:2.2;stroke-linecap:round}
.top nav{position:relative;display:flex;gap:2px;margin:0 auto;font-size:15px}
.top nav a{position:relative;z-index:1;padding:9px 13px;border-radius:11px;text-decoration:none;color:var(--dmut);font-weight:600;transition:color 150ms ease}
.top nav a.on{color:#fff}
.ind{position:absolute;left:0;top:0;height:100%;width:0;border-radius:11px;background:#313545;opacity:0;transition:transform 320ms var(--ease),opacity 200ms ease}
.top .r{display:flex;gap:8px;align-items:center}
.top .btn.sm{border-radius:13px}
@media(max-width:1000px){.top nav{display:none}.top .r{margin-left:auto}}
@media(max-width:480px){.top .login{display:none}}

/* portada: el telefono se puede tocar */
.hero{padding:calc(78px + clamp(36px,5vw,72px)) 0 clamp(56px,7vw,96px);overflow:hidden}
@keyframes up{from{opacity:0;translate:0 24px}}
.hero h1{animation:up 800ms var(--ease) backwards}.hero .row>div:first-child{animation:up 800ms var(--ease) 140ms backwards}
.stage>*{animation:up 800ms var(--ease) backwards}.stage>.ph{animation-delay:240ms}.stage>.tag{animation-delay:340ms}.stage>.mini{animation-delay:440ms}
.hero h1{font-size:clamp(38px,6.2vw,88px);line-height:1;max-width:17ch}
.hero .row{display:grid;grid-template-columns:minmax(0,.36fr) minmax(0,.64fr);gap:40px;align-items:center;margin-top:clamp(28px,4vw,56px)}
.hero .lead{margin-top:0}
.hero .cta{display:flex;gap:12px;flex-wrap:wrap;margin-top:30px}
.facts{display:flex;gap:10px 26px;flex-wrap:wrap;margin:28px 0 0;padding:0;list-style:none;color:var(--dmut);font-size:15.5px}
.facts li{display:flex;align-items:center;gap:8px}
.facts .ic{width:18px;height:18px;color:var(--acc)}
.stage{display:flex;align-items:center;justify-content:flex-end;gap:18px}
.tag{position:relative;z-index:2;flex:none;width:196px;height:136px;margin-right:-64px;border:0;border-radius:20px;background:linear-gradient(140deg,#c9460f,#a33308);color:#fff;padding:18px;text-align:left;font:inherit;cursor:pointer;box-shadow:0 24px 44px rgba(0,0,0,.45);transform:rotate(-5deg);transition:transform 160ms var(--ease),translate 400ms var(--ease)}
.tag:active{transform:rotate(-5deg) scale(.97)}
/* tras el primer toque el telefono queda encima de la tarjeta */
.used .ph{z-index:3}.used .tag{translate:-22px 0}
.tag svg{width:32px;height:32px;fill:none;stroke:#fff;stroke-width:2;stroke-linecap:round}
.tag b{display:block;font-family:var(--display);font-size:22px;line-height:1.1;margin-top:10px}.tag small{font-size:14px}
.ring{position:absolute;left:50%;top:50%;width:190px;height:190px;margin:-95px 0 0 -95px;border-radius:50%;border:2.5px solid var(--acc);opacity:0;pointer-events:none;animation:ring 2.8s var(--ease) infinite}
.ring+.ring{animation-delay:.9s}
.used .ring{animation:none}
@keyframes ring{0%{transform:scale(.5);opacity:.8}100%{transform:scale(1.9);opacity:0}}
.ph{--c:#0f766e;position:relative;isolation:isolate;flex:none;width:244px;height:500px;border-radius:38px;border:8px solid #3a3e4b;background:#fff;color:var(--ink);overflow:hidden;box-shadow:0 30px 60px rgba(0,0,0,.5)}
.light .ph{box-shadow:0 24px 50px rgba(20,22,28,.22);border-color:var(--ink)}
.ph .scr{height:100%;padding:24px 14px 16px;text-align:center}
.ph .av{width:56px;height:56px;border-radius:17px;background:var(--c);color:#fff;display:grid;place-items:center;font-weight:700;font-size:23px;margin:0 auto 9px;transition:background-color 200ms ease}
.ph .nm{display:block;font-size:18px;font-weight:700;overflow-wrap:anywhere;line-height:1.2}
.ph .tg{display:block;color:#5d616f;font-size:14px;margin:2px 0 14px}
.pb{display:flex;align-items:center;justify-content:center;width:100%;height:38px;border-radius:12px;border:1.5px solid #dcdbd6;background:#fff;color:var(--ink);font:600 14px/1 inherit;font-family:inherit;margin-bottom:7px;cursor:pointer;transition:transform 160ms var(--ease),background-color 200ms ease,border-color 200ms ease}
.pb{gap:7px;padding:0 6px;font-size:13px;white-space:nowrap}.pb svg{width:16px;height:16px;flex:none;fill:none;stroke:currentColor;stroke-width:1.9;stroke-linecap:round;stroke-linejoin:round}
.pb:active{transform:scale(.97)}
.pb.m{background:var(--c);border-color:var(--c);color:#fff}
.pt{position:absolute;left:10px;right:10px;bottom:12px;background:var(--ink);color:#fff;border-radius:12px;padding:10px 12px;font-size:14px;line-height:1.35;text-align:left;opacity:0;transform:translateY(8px);pointer-events:none;transition:opacity 200ms var(--ease),transform 200ms var(--ease)}
.pt.on{opacity:1;transform:none}
.scan{position:absolute;inset:0;z-index:3;background:linear-gradient(rgba(9,11,26,.18),rgba(9,11,26,.42)),radial-gradient(120% 70% at 12% 104%,#ff8a3c 0,transparent 58%),radial-gradient(95% 62% at 100% 78%,#e2457e 0,transparent 62%),radial-gradient(110% 70% at 78% 4%,#3f63e6 0,transparent 66%),radial-gradient(90% 60% at 0% 30%,#7b3fd1 0,transparent 60%),#131838;text-shadow:0 1px 10px rgba(6,8,20,.55);color:#fff;display:grid;place-content:center;justify-items:center;gap:12px;font-weight:650;font-size:15px;text-align:center;padding:0 16px}
.scan svg{width:54px;height:54px;fill:none;stroke:rgba(255,255,255,.82);filter:drop-shadow(0 1px 8px rgba(6,8,20,.5));stroke-width:2;stroke-linecap:round;transition:stroke 200ms ease,transform 200ms var(--ease)}
.scan .clk{position:absolute;top:44px;left:0;right:0;font-family:var(--display);font-size:54px;font-weight:600;line-height:1;letter-spacing:-.02em}
.scan span{max-width:17ch;color:#fff}
#stage .scan{cursor:pointer}
.scan.hit svg{stroke:#fff;transform:scale(1.18)}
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
@media(max-width:700px){.stage{flex-direction:column;align-items:stretch;gap:14px}.tag,.tag:active{transform:none}.tag{width:100%;height:auto;margin:0;display:grid;grid-template-columns:auto 1fr;gap:0 14px;align-items:center}.tag svg{grid-row:span 2}.tag b{margin:0}.tag{margin-bottom:-34px}.used .tag{translate:0 -12px}.ph{align-self:center}.mini{width:100%}}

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

.shot{border-radius:20px;border:1px solid var(--line);box-shadow:0 24px 60px rgba(20,22,28,.13);overflow:hidden;background:var(--surface)}
.shot img{display:block;width:100%;height:auto}
.where{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:clamp(28px,6vw,88px);align-items:center}
.chips{display:flex;flex-wrap:wrap;gap:10px}
.chips span{padding:10px 18px;border-radius:99px;background:var(--surface);border:1px solid var(--line);font-weight:600;font-size:16px}
@media(max-width:860px){.where{grid-template-columns:1fr}}
/* la IA en cifras */
.sr{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%);white-space:nowrap}
#ia .head{max-width:1000px}
.nums{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:clamp(20px,3vw,40px);margin-top:8px}
.num small{display:block;color:var(--acc);font-weight:700;font-size:14.5px;margin-bottom:6px}
.num b{display:block;font-family:var(--display);font-weight:700;font-size:clamp(46px,5.4vw,72px);line-height:1;letter-spacing:-.03em;font-variant-numeric:tabular-nums}
.num b span{font-size:.5em;margin-left:3px;color:var(--dmut)}
.num .meter{display:block;height:4px;border-radius:4px;background:#2a2d38;margin:16px 0 14px;overflow:hidden}
.num .meter i{display:block;height:100%;width:var(--p);background:var(--acc);border-radius:4px;transform-origin:left}
.num p{font-size:16.5px;max-width:26ch}
.num cite{display:block;font-style:normal;color:var(--dmut);font-size:13.5px;margin-top:8px}
.rv .meter i{transform:scaleX(0);transition:transform 900ms var(--ease) calc(var(--d,0ms) + 150ms)}
.rv.in .meter i{transform:none}
.pyme{color:var(--dmut);font-size:16.5px;margin-top:32px;max-width:70ch}
.cmp{margin-top:clamp(48px,6vw,80px)}
.cmp h3{font-family:var(--display);font-size:clamp(24px,2.6vw,32px);font-weight:700;max-width:24ch}
.cmp table{width:100%;border-collapse:collapse;margin-top:24px}
.cmp th,.cmp td{text-align:left;vertical-align:top;padding:18px 20px 18px 0;border-top:1px solid #2a2d38;font-weight:400}
.cmp thead th{border-top:0;font-weight:700;font-size:14.5px;color:var(--dmut);padding-bottom:12px}
.cmp thead th:last-child{color:var(--acc)}
.cmp tbody th{font-weight:650;width:17%;white-space:nowrap}
.cmp td:nth-child(2){color:var(--dmut);width:36%}
.cmp td:last-child{font-size:18px}
.ainote,.src{color:var(--dmut);font-size:14.5px;margin-top:24px;max-width:78ch}
.src a{color:inherit;text-decoration:underline;text-underline-offset:3px}
@media(max-width:900px){.nums{grid-template-columns:repeat(2,minmax(0,1fr));row-gap:36px}}
@media(max-width:700px){.cmp thead{display:none}.cmp tr{display:block;padding:18px 0;border-top:1px solid #2a2d38}
.cmp th,.cmp td{display:block;width:auto!important;border:0;padding:0}.cmp tbody th{margin-bottom:8px;color:var(--acc)}
.cmp td::before{content:attr(data-l);display:block;font-size:13.5px;font-weight:700;color:var(--dmut);margin-top:10px}}
.faq{max-width:820px}
details{border-bottom:1px solid var(--line)}
details:first-of-type{border-top:1px solid var(--line)}
summary{cursor:pointer;list-style:none;padding:20px 0;font-weight:650;font-size:18.5px;display:flex;justify-content:space-between;gap:16px;align-items:center}
summary::-webkit-details-marker{display:none}
summary::after{content:"+";font-size:26px;font-weight:400;color:var(--btn);line-height:1;flex:none;transition:transform 200ms var(--ease)}
details[open] summary::after{transform:rotate(45deg)}
details p{color:var(--mut);padding:0 40px 22px 0;max-width:68ch}
/* tarjetas de lo que incluye */
.bento{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:16px}
.bc{grid-column:span 2;background:var(--surface);border:1px solid var(--line);border-radius:22px;padding:26px;display:flex;flex-direction:column;gap:8px;min-height:236px;transition:transform 200ms var(--ease),border-color 200ms ease}
.bc.w{grid-column:span 4}
.bc.k{background:var(--ink);border-color:var(--ink);color:#fff}
.bc h3{font-size:21px}
.bc p{color:var(--mut);font-size:16px;max-width:46ch}.bc.k p{color:var(--dmut)}
.bc .viz{margin-top:auto;padding-top:20px}
.seg{display:inline-flex;flex-wrap:wrap;gap:4px;padding:5px;border-radius:14px;background:#262a35}
.seg span{padding:9px 14px;border-radius:10px;font-weight:600;font-size:14.5px;color:var(--dmut);transition:background-color 250ms ease,color 250ms ease}
.seg span.on{background:var(--acc);color:var(--ink)}
.cloud{display:flex;flex-wrap:wrap;gap:6px}
.cloud span{padding:6px 11px;border-radius:99px;background:var(--bg);border:1px solid var(--line);font-size:14px;font-weight:600}
.dots{display:flex;gap:8px}.dots i{width:30px;height:30px;border-radius:50%}
.bars{display:flex;align-items:flex-end;gap:7px;height:72px}
.bars i{flex:1;border-radius:6px 6px 0 0;background:#d9d7d0;transform-origin:bottom}.bars i:last-child{background:var(--acc)}
.pair{display:flex;gap:10px;align-items:center}.pair .ic{width:40px;height:40px;color:var(--btn)}
@media(max-width:900px){.bc,.bc.w{grid-column:span 6;min-height:0}}

/* aparicion al hacer scroll (solo la activa el script) */
.rv{opacity:0;translate:0 20px;transition:opacity 650ms var(--ease) var(--d,0ms),translate 650ms var(--ease) var(--d,0ms)}
.bc.rv{transition:opacity 650ms var(--ease) var(--d,0ms),translate 650ms var(--ease) var(--d,0ms),transform 200ms var(--ease),border-color 200ms ease}
.rv.in{opacity:1;translate:0 0}
.rv .bars i{transform:scaleY(0);transition:transform 700ms var(--ease)}
.rv.in .bars i{transform:none}
.bars i:nth-child(2){transition-delay:60ms}.bars i:nth-child(3){transition-delay:120ms}.bars i:nth-child(4){transition-delay:180ms}.bars i:nth-child(5){transition-delay:240ms}.bars i:nth-child(6){transition-delay:300ms}.bars i:nth-child(7){transition-delay:360ms}

/* pedir demostracion */
.dgrid{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:clamp(28px,5vw,72px);align-items:start}
.final h2{font-size:clamp(29px,3.3vw,44px)}
.dlist{list-style:none;margin:32px 0 0;padding:0;display:grid;gap:16px;font-size:18px}
.dlist li{display:flex;gap:12px;align-items:flex-start}
.dlist .ic{color:var(--acc);margin-top:3px}
.dalt{margin-top:32px;display:flex;gap:12px;flex-wrap:wrap}
.dform{background:var(--surface);color:var(--ink);border-radius:24px;padding:clamp(22px,3vw,34px);display:grid;gap:16px}
.dform h3{font-family:var(--display);font-size:25px;font-weight:700}
.dform label{display:grid;gap:6px;font-weight:650;font-size:14.5px}
.dform label small{font-weight:400;color:var(--mut)}
.dform input,.dform select,.dform textarea{width:100%;height:50px;border-radius:12px;border:1.5px solid #8f8d86;padding:0 14px;font:inherit;font-weight:400;background:#fff;color:var(--ink)}
.dform textarea{height:92px;padding:12px 14px;resize:vertical}
.dform input:focus-visible,.dform select:focus-visible,.dform textarea:focus-visible{outline:2.5px solid var(--acc);outline-offset:2px}
.two{display:grid;grid-template-columns:1fr 1fr;gap:14px}
@media(max-width:520px){.two{grid-template-columns:1fr}}
.hp{position:absolute;left:-9999px;width:1px;height:1px;overflow:hidden}
.dform .btn{width:100%}
.dnote{font-size:14px;color:var(--mut)}
.derr{background:#fdecea;color:#8c1d18;border-radius:12px;padding:12px 14px;font-weight:600}
.dpage{background:var(--bg);border-radius:12px;padding:12px 14px;font-size:14.5px}
.dok{text-align:center;padding:clamp(28px,5vw,56px) 20px;gap:12px;justify-items:center}
.dok i{width:64px;height:64px;border-radius:50%;background:#12805c;color:#fff;display:grid;place-items:center}
.dok .ic{width:32px;height:32px;stroke-width:2.6}
@media(max-width:860px){.dgrid{grid-template-columns:1fr}}

/* pie */
footer{background:var(--ink);color:var(--dmut);border-top:1px solid #262932;padding:60px 0 28px;font-size:15.5px}
.fgrid{display:grid;grid-template-columns:1.5fr 1fr 1fr 1fr;gap:32px}
.fgrid .brand{margin-bottom:14px}
.fgrid p{max-width:32ch}
.fh{color:#fff;font-weight:650;font-size:14.5px;margin-bottom:10px}
.fgrid a:not(.brand){display:block;text-decoration:none;padding:6px 0;color:var(--dmut);transition:color 150ms ease}
.fend{display:flex;justify-content:space-between;gap:10px 24px;flex-wrap:wrap;margin-top:48px;padding-top:22px;border-top:1px solid #262932;font-size:14px}
@media(max-width:820px){.fgrid{grid-template-columns:1fr 1fr}}
@media(max-width:480px){.fgrid{grid-template-columns:1fr}}
@media(hover:hover) and (pointer:fine){.btn.pri:hover{background:var(--btn-h)}.btn.ghost:hover{border-color:#fff}.top nav a:hover{color:#fff}.fgrid a:not(.brand):hover{color:#fff}.bc:hover{transform:translateY(-4px);border-color:#b9b7af}.bc.k:hover{border-color:var(--ink)}}
@media(prefers-reduced-motion:reduce){html{scroll-behavior:auto}.ring{animation:none}.btn,.pb,.tag,.ml u,summary::after{transition:none}.btn:active,.pb:active{transform:none}.tag:active{transform:rotate(-5deg)}.pt{transition:opacity 200ms ease;transform:none}.hero h1,.hero .row>div:first-child,.stage>*{animation:none}.ind,.seg span,.bc{transition:none}.bc:hover{transform:none}}
"""

STEPS = [
    ("El cliente acerca su teléfono", "A la tarjeta o al sticker de la mesa, la caja o la puerta. No instala nada."),
    ("Se abre tu página", "Con tu logo, tu color y los botones que elijas."),
    ("Tú ves el resultado", "Cada toque y cada clic quedan en tu panel."),
]
# Cifras de terceros: cada una con su fuente. No cambiar un numero sin cambiar la fuente.
AI_STATS = [
    ("39,9", "Bogotá", "de las empresas ya implementa IA o piensa implementarla.", "Encuesta Ritmo Empresarial, 2025"),
    ("42", "Colombia", "de las empresas ya la usa. Un año antes era el 34\u00a0%.", "Strand Partners para AWS, 2026"),
    ("74", "Colombia", "de las que la usan se queda sobre todo en tareas básicas.", "Strand Partners para AWS, 2026"),
    ("12", "Colombia", "hace un uso avanzado, con sistemas hechos a su medida.", "Strand Partners para AWS, 2026"),
]
AI_SOURCES = [
    ("Encuesta Ritmo Empresarial, 22 cámaras de comercio (La República, 9 de septiembre de 2025)",
     "https://www.larepublica.co/empresas/encuesta-de-las-camaras-revela-que-42-de-las-empresas-preve-aumentar-ventas-4220294"),
    ("«Desbloqueando el potencial de la IA en Colombia», Strand Partners para AWS (Infobae, 3 de agosto de 2026)",
     "https://www.infobae.com/tecno/2026/08/03/colombia-adopta-ia-a-toda-velocidad-una-empresa-cada-cinco-minutos-se-suma-a-la-tendencia/"),
]
AI_VS = [
    ("Reseñas", "La misma respuesta para todos: «Gracias por tu comentario».",
     "Una respuesta que nombra lo que el cliente contó, con el tono de tu local."),
    ("Clientes", "Un mensaje masivo, igual para toda la lista.",
     "Un mensaje a quien lleva un mes sin volver, con su nombre y el premio que le falta."),
    ("Tus cifras", "Copiar números en un chat y preguntar qué significan.",
     "Un resumen del mes con tus toques, clics y visitas: qué funcionó y qué cambiar."),
    ("Publicaciones", "Textos que servirían para cualquier local.",
     "Borradores con tu menú, tus horarios y tu forma de hablar."),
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
  var ICON = {
    review: '<path d="M12 3.5l2.6 5.4 5.9.8-4.3 4.1 1 5.8L12 16.9 6.8 19.6l1-5.8L3.5 9.7l5.9-.8z"/>',
    menu: '<path d="M7 3v18"/><path d="M5 3v5a2 2 0 0 0 4 0V3"/><path d="M17 3c-2 2-2.5 5-2.5 8H17z"/><path d="M17 3v18"/>',
    instagram: '<rect x="4" y="4" width="16" height="16" rx="4.5"/><circle cx="12" cy="12" r="3.6"/><path d="M16.8 7.2h.01"/>',
    whatsapp: '<path d="M4 20l1.3-4.2A8 8 0 1 1 8.4 19z"/>',
    maps: '<path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0c0 5.4-6.5 11-6.5 11z"/><circle cx="12" cy="10" r="2.4"/>',
    phone: '<path d="M6 3h3l1.5 4.5-2 1.5a12 12 0 0 0 6.5 6.5l1.5-2L21 15v3a3 3 0 0 1-3 3C10.3 21 3 13.7 3 6a3 3 0 0 1 3-3z"/>',
    facebook: '<path d="M14 21v-8h3l.5-3.5H14V7.6c0-1.1.5-1.9 2-1.9h1.6V2.8c-.6-.1-1.6-.2-2.6-.2-2.6 0-4.3 1.6-4.3 4.4v2.5H8V13h2.7v8"/>',
    tiktok: '<circle cx="7.5" cy="17" r="3"/><path d="M10.5 17V4c.6 2.6 2.6 4.4 5.5 4.7"/>'
  };
  var st = { name: 'La Parrilla', color: '#0f766e', kinds: ['review', 'menu', 'instagram', 'whatsapp', 'maps'], taps: 0, clicks: {} };
  var calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  var $ = function (id) { return document.getElementById(id); };
  function el(tag, cls, text) { var n = document.createElement(tag); if (cls) n.className = cls; if (text != null) n.textContent = text; return n; }

  // hasta el primer toque, el telefono de la portada esta bloqueado: la pagina solo se abre al leer la tarjeta
  var opened = false;
  function veilFor(text) {
    var v = el('div', 'scan'), d = new Date();
    v.appendChild(el('b', 'clk', d.getHours() + ':' + ('0' + d.getMinutes()).slice(-2)));
    v.insertAdjacentHTML('beforeend', '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8.5 8.5a5 5 0 0 1 0 7M12 6a8.5 8.5 0 0 1 0 12M15.5 3.5a12 12 0 0 1 0 17"/></svg>');
    v.appendChild(el('span', '', text)); return v;
  }
  function drawPhones() {
    document.querySelectorAll('[data-phone]').forEach(function (ph) {
      var scr = el('div', 'scr'), name = st.name.trim() || 'Tu local';
      ph.style.setProperty('--c', st.color);
      scr.appendChild(el('div', 'av', name.charAt(0).toUpperCase()));
      scr.appendChild(el('span', 'nm', name));
      scr.appendChild(el('span', 'tg', 'Gracias por visitarnos'));
      st.kinds.forEach(function (k, i) { var b = el('button', i ? 'pb' : 'pb m'); b.type = 'button'; b.dataset.k = k;
        b.innerHTML = '<svg viewBox="0 0 24 24" aria-hidden="true">' + ICON[k] + '</svg>'; b.appendChild(el('span', '', K[k][0])); scr.appendChild(b); });
      if (!st.kinds.length) scr.appendChild(el('span', 'tg', 'Elige al menos un botón.'));
      var toast = el('div', 'pt'); toast.setAttribute('role', 'status');
      ph.replaceChildren(scr, toast);
      if (!opened && ph.closest('#stage')) ph.appendChild(veilFor('Acerca el teléfono a la tarjeta'));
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

  // el telefono se acerca a la tarjeta, la lee y abre la pagina (como en el video)
  var scanning = false, EASE = 'cubic-bezier(0.23,1,0.32,1)';
  function rings(stage) {
    stage.querySelectorAll('.ring').forEach(function (r, i) {
      r.animate([{ transform: 'scale(.5)', opacity: .9 }, { transform: 'scale(2)', opacity: 0 }], { duration: 900, delay: i * 160, easing: EASE }); });
  }
  function counted() { st.taps++; drawPanel(); say('Un toque más en tu panel. Ahora toca un botón del teléfono.'); }
  $('tapcard').addEventListener('click', function () {
    var stage = $('stage'), card = this, ph = stage.querySelector('.ph'); stage.classList.add('used');
    var idle = ph.querySelector('.scan');
    if (calm || !ph.animate) { opened = true; if (idle) idle.remove(); return counted(); }
    if (scanning) { rings(stage); return counted(); }
    scanning = true;
    var a = card.getBoundingClientRect(), b = ph.getBoundingClientRect();
    var dx = (a.left + a.width / 2) - (b.left + b.width / 2), dy = (a.top + a.height / 2) - (b.top + b.height / 2);
    var k = Math.min(1, 96 / (Math.hypot(dx, dy) || 1)); dx *= k; dy *= k;
    var near = 'translate(' + dx.toFixed(1) + 'px,' + dy.toFixed(1) + 'px) rotate(' + (dx < -20 ? -7 : 0) + 'deg) scale(1.04)';
    var veil = idle || ph.appendChild(veilFor('')), label = veil.querySelector('span'); opened = true;
    label.textContent = 'Acercando el teléfono…';
    if (!idle) veil.animate([{ opacity: 0 }, { opacity: 1 }], { duration: 160, easing: 'ease' });
    var move = ph.animate([{ transform: 'none', easing: EASE }, { transform: near, offset: .3 }, { transform: near, offset: .68, easing: 'cubic-bezier(0.77,0,0.175,1)' }, { transform: 'none' }], { duration: 1700 });
    setTimeout(function () { veil.classList.add('hit'); label.textContent = 'Tarjeta detectada'; rings(stage); counted(); }, 480);
    setTimeout(function () {
      var scr = ph.querySelector('.scr');
      if (scr) scr.animate([{ opacity: 0, transform: 'translateY(16px)' }, { opacity: 1, transform: 'none' }], { duration: 320, easing: EASE });
      var out = veil.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 220, easing: 'ease', fill: 'forwards' });
      out.onfinish = function () { veil.remove(); };
    }, 1000);
    move.onfinish = move.oncancel = function () { scanning = false; veil.remove(); };
  });
  document.addEventListener('click', function (ev) {
    if (ev.target.closest('#stage .scan') && !scanning) return $('tapcard').click();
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
    var p = $('pedido'); if (!p) return; p.textContent = 'Va con tu solicitud. ' + text; p.hidden = false; $('fPagina').value = text;
  });
  drawPhones(); drawPanel();

  // cabecera: marca la seccion que se esta viendo
  var nav = $('nav'), ind = $('ind'), links = Array.prototype.slice.call(nav.querySelectorAll('a'));
  function mark(id) {
    var hit = null;
    links.forEach(function (a) { var on = a.hash === '#' + id; a.classList.toggle('on', on); if (on) hit = a; });
    if (!hit) { ind.style.opacity = 0; return; }
    ind.style.width = hit.offsetWidth + 'px'; ind.style.transform = 'translateX(' + hit.offsetLeft + 'px)'; ind.style.opacity = 1;
  }
  if ('IntersectionObserver' in window) {
    var spy = new IntersectionObserver(function (items) {
      items.forEach(function (it) { if (it.isIntersecting) mark(it.target.id); });
    }, { rootMargin: '-45% 0px -50% 0px' });
    document.querySelectorAll('main section').forEach(function (sec) { if (!sec.id) sec.id = 's' + Math.random().toString(36).slice(2, 7); spy.observe(sec); });
  }

  // las tres formas de abrir se van alternando
  var seg = $('seg');
  if (seg && !calm) { var si = 0; setInterval(function () {
    seg.children[si].classList.remove('on'); si = (si + 1) % seg.children.length; seg.children[si].classList.add('on'); }, 2400); }

  // aparicion al hacer scroll
  if (!calm && 'IntersectionObserver' in window) {
    var show = new IntersectionObserver(function (items) {
      items.forEach(function (it) { if (it.isIntersecting) { it.target.classList.add('in'); show.unobserve(it.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    document.querySelectorAll('.head, .prob > *, .how > *, .build > *, .vs > div, .bento > *, .shot, .where > *, .num, .cmp, .faq details, .dgrid > *').forEach(function (n) {
      var i = Array.prototype.indexOf.call(n.parentNode.children, n);
      n.style.setProperty('--d', Math.min(i, 5) * 70 + 'ms'); n.classList.add('rv'); show.observe(n);
    });
  }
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


def landing_page(has_video=True, has_shot=True, sent=False, error=""):
    steps = "".join(f"<li><h3>{e(t)}</h3><p>{e(d)}</p></li>" for t, d in STEPS)
    cloud = "".join(f"<span>{e(n)}</span>" for _, n, _ in KINDS)
    dots = "".join(f'<i style="background:{c}"></i>' for c, _ in COLORS)
    common = "".join(f'<li>{ic("x")}<span>{e(t)}</span></li>' for t in COMMON)
    ours = "".join(f'<li>{ic("check")}<span>{e(t)}</span></li>' for t in OURS)
    nums = "".join(
        f'<div class="num"><small>{e(w)}</small><b>{n}<span>%</span></b>'
        f'<span class="meter" aria-hidden="true"><i style="--p:{n.replace(",", ".")}%"></i></span>'
        f'<p>{e(t)}</p><cite>{e(src)}</cite></div>' for n, w, t, src in AI_STATS)
    ai_rows = "".join(
        f'<tr><th scope="row">{e(k)}</th><td data-l="Uso básico">{e(a)}</td>'
        f'<td data-l="Con el contexto de tu negocio">{e(b)}</td></tr>' for k, a, b in AI_VS)
    ai_src = " · ".join(f'<a href="{e(u)}" target="_blank" rel="noopener noreferrer">{e(t)}</a>' for t, u in AI_SOURCES)
    places = "".join(f"<span>{e(p)}</span>" for p in PLACES)
    faq = "".join(f"<details><summary>{e(q)}</summary><p>{e(a)}</p></details>" for q, a in FAQ)
    swatches = "".join(
        f'<label style="--c:{c}"><input type="radio" name="color" value="{c}" data-name="{e(n)}" aria-label="{e(n)}"{" checked" if i == 0 else ""}></label>'
        for i, (c, n) in enumerate(COLORS))
    checks = "".join(
        f'<label><input type="checkbox" value="{k}"{" checked" if on else ""}>{e(n)}</label>' for k, n, on in KINDS)
    wa_digits = re.sub(r"\D", "", WHATSAPP)
    buttons = contact_buttons()
    alt = f'<div class="dalt">{buttons}</div>' if buttons else ""
    fcontact = "".join(x for x in (
        f'<a href="https://wa.me/{wa_digits}" target="_blank" rel="noopener">WhatsApp</a>' if wa_digits else "",
        f'<a href="mailto:{e(EMAIL)}">{e(EMAIL)}</a>' if EMAIL else "",
        '<a href="#contacto">Formulario de demostración</a>'))
    if sent:
        form = f"""<div class="dform dok" role="status"><i>{ic('check')}</i><h3>Recibimos tu solicitud</h3>
    <p>Te vamos a escribir al teléfono que nos dejaste para coordinar la visita.</p></div>"""
    else:
        options = "".join(f"<option>{e(p)}</option>" for p in PLACES)
        problem = f'<p class="derr" role="alert">{e(error)}</p>' if error else ""
        form = f"""<form class="dform" method="post" action="/solicitud">
    <h3>Cuéntanos de tu local</h3>
    {problem}
    <div class="two"><label>Tu nombre<input name="nombre" required maxlength="80" autocomplete="name"></label>
      <label>Nombre del local<input name="local" required maxlength="80" autocomplete="organization"></label></div>
    <div class="two"><label>WhatsApp o teléfono<input name="telefono" type="tel" required maxlength="30" autocomplete="tel" inputmode="tel"></label>
      <label>Tipo de local<select name="tipo">{options}<option>Otro</option></select></label></div>
    <label>Mensaje <small>Opcional</small><textarea name="mensaje" maxlength="500"></textarea></label>
    <p class="dpage" id="pedido" hidden></p><input type="hidden" name="pagina" id="fPagina">
    <label class="hp" aria-hidden="true">No llenar<input name="web" tabindex="-1" autocomplete="off"></label>
    <button class="btn pri">Pedir demostración</button>
    <p class="dnote">Usamos estos datos solo para contactarte por tu demostración.</p>
  </form>"""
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
<header class="top"><div class="bar">
  <a class="brand" href="#inicio"><span class="logo">{WAVE}</span>NFC Tap</a>
  <nav aria-label="Secciones" id="nav"><span class="ind" id="ind"></span><a href="#como">Cómo funciona</a><a href="#arma">Arma la tuya</a><a href="#ventajas">Ventajas</a><a href="#panel">Panel</a><a href="#preguntas">Preguntas</a></nav>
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
        <p class="mmsg" id="mMsg" aria-live="polite">Pruébalo: toca la tarjeta naranja para acercar el teléfono y luego usa sus botones.</p></div>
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
  <div class="bento">
    <div class="bc w k"><h3>Tú eliges qué abre la tarjeta</h3><p>Una página con tus botones, directo a la reseña de Google o directo a tu sitio web. Lo cambias desde tu panel y la tarjeta sigue siendo la misma.</p>
      <div class="viz"><div class="seg" id="seg"><span class="on">Página con botones</span><span>Reseña directa</span><span>Sitio web</span></div></div></div>
    <div class="bc"><h3>Sin app, y con QR de respaldo</h3><p>Se abre en el navegador de iPhone y Android. Los teléfonos sin NFC usan el código QR de la misma tarjeta.</p>
      <div class="viz pair">{ic('phone')}{ic('qr')}</div></div>
    <div class="bc"><h3>Todos tus enlaces</h3><p>Los que uses, en el orden que quieras.</p>
      <div class="viz cloud">{cloud}</div></div>
    <div class="bc"><h3>Tu marca</h3><p>Tu logo, tu nombre y tu color en la página que ve el cliente.</p>
      <div class="viz dots">{dots}</div></div>
    <div class="bc"><h3>Estadísticas</h3><p>Toques por día, clics por botón y aviso si una tarjeta lleva días sin uso.</p>
      <div class="viz bars" aria-hidden="true"><i style="height:30%"></i><i style="height:46%"></i><i style="height:38%"></i><i style="height:62%"></i><i style="height:54%"></i><i style="height:78%"></i><i style="height:100%"></i></div></div>
  </div>
</div></section>

<section id="panel" class="tight"><div class="wrap">
  <div class="head"><h2>Todo lo que pasa con tus tarjetas, en una pantalla.</h2>
    <p class="lead">Entras con tu usuario desde el computador o el teléfono. Ves los toques, editas tus botones y cambias tu logo y tu color.</p></div>
  {shot}
</div></section>

<section id="ia" class="dark"><div class="wrap">
  <div class="head"><h2>En Bogotá, 4 de cada 10 empresas apuestan por la IA. <em>Pocas le sacan provecho.</em></h2>
    <p class="lead">Tener una herramienta de IA no es lo mismo que ponerla a trabajar con los datos de tu negocio. Esto dicen las encuestas:</p></div>
  <div class="nums">{nums}</div>
  <p class="pyme">Entre las pymes colombianas, el 40&nbsp;% usa IA y el 10&nbsp;% hace un uso avanzado (Strand Partners para AWS, 2026).</p>
  <div class="cmp">
    <h3>La diferencia está en el contexto.</h3>
    <table><thead><tr><th scope="col"><span class="sr">Tarea</span></th><th scope="col">Uso básico</th><th scope="col">Con el contexto de tu negocio</th></tr></thead>
      <tbody>{ai_rows}</tbody></table>
    <p class="ainote">Las funciones de IA de NFC Tap están en desarrollo. Pregunta por ellas en tu demostración.</p>
  </div>
  <p class="src">Fuentes: {ai_src}. La cifra de Bogotá suma a quienes ya la implementan y a quienes piensan hacerlo; las demás son de Colombia.</p>
</div></section>

<section><div class="wrap where">
  <div><h2>Sirve donde haya una mesa o un mostrador.</h2>
    <p class="lead">Tarjetas para la mesa y la caja, y stickers para la carta, la puerta o la vitrina.</p></div>
  <div class="chips">{places}</div>
</div></section>

<section id="preguntas" class="tight"><div class="wrap">
  <div class="head"><h2>Lo que suelen preguntarnos.</h2></div>
  <div class="faq">{faq}</div>
</div></section>

<section id="contacto" class="dark final"><div class="wrap dgrid">
  <div>
    <h2>Pide tu demostración y pruébalo con tu propio teléfono.</h2>
    <p class="lead">Vamos a tu local, sin compromiso. Esto es lo que hacemos en la visita:</p>
    <ul class="dlist">
      <li>{ic('check')}<span>Tocas una tarjeta con tu teléfono y ves cómo se abre.</span></li>
      <li>{ic('check')}<span>Armamos tu página con tu logo, tu color y tus enlaces.</span></li>
      <li>{ic('check')}<span>Vemos juntos dónde conviene poner las tarjetas en tu local.</span></li>
    </ul>
    {alt}
  </div>
  {form}
</div></section>
</main>
<footer><div class="wrap">
  <div class="fgrid">
    <div><a class="brand" href="#inicio"><span class="logo">{WAVE}</span>NFC Tap</a>
      <p>Tarjetas y stickers NFC para que tus clientes dejen su reseña, vean tu menú y te sigan con un solo toque.</p></div>
    <nav aria-label="Producto"><p class="fh">Producto</p><a href="#como">Cómo funciona</a><a href="#ventajas">Ventajas</a><a href="#panel">El panel</a><a href="#preguntas">Preguntas frecuentes</a></nav>
    <nav aria-label="Para tu local"><p class="fh">Para tu local</p><a href="#arma">Arma tu página</a><a href="#contacto">Pedir demostración</a><a href="/login">Entrar al panel</a></nav>
    <div><p class="fh">Contacto</p>{fcontact}</div>
  </div>
  <div class="fend"><span>© 2026 NFC Tap</span><span>Google es una marca de Google LLC. NFC Tap no está afiliado a Google.</span></div>
</div></footer>
<script>{JS}</script>
</body></html>"""
