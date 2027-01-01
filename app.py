"""nfc-tap: enlaces dinamicos para tarjetas y stickers NFC de restaurantes.

Cada tag se graba una sola vez con  http://TU-DOMINIO/r/<codigo>.
Al tocarlo, el telefono abre en el navegador (sin instalar nada) lo que el
restaurante tenga configurado en el panel:
  - una pagina con botones personalizables (resena, menu, redes, WhatsApp...)
  - o un salto directo a la resena de Google o al sitio web.

El panel pide usuario y clave. Hay dos tipos de usuario:
  - admin: ve y administra todos los restaurantes y sus accesos
  - restaurante: solo ve y edita el suyo

Modulos: core.py (datos y reglas), ui.py (HTML), app.py (servidor).

Uso:
    python app.py                -> solo este PC   (http://localhost:8765)
    python app.py --lan          -> tambien telefonos en la misma red WiFi
    python app.py --reset-admin  -> genera una clave nueva para "admin" y sale
"""
import hmac
import os
import re
import secrets
import sys
from pathlib import Path
from datetime import datetime
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, quote, urlencode, urlparse

import landing
import ui
from core import (IMAGE_TYPES, KINDS, MAX_BODY, MAX_LOGO, PORT, SESSION_DAYS, UPLOADS, _fails,
                  add_visit, clean_loyalty, clean_phone, customer_by_token, delete_customer, join_customer,
                  loyalty, pin_ok, redeem, stamps_of, visit_today,
                  add_link, can_edit, check_pw, clean_account, clean_fields, clean_link,
                  destination, device_of, hash_pw, image_ext, init_db, link_target, links_of,
                  login_blocked, login_failed, make_slug, new_session, now_str, parse_multipart,
                  query, remove_logo_file, reset_admin, session_user)

SITE = Path(__file__).resolve().parent / "site"      # landing: video, poster y captura
_joins = {}      # ip -> [altas de clientes, inicio de la ventana]
_leads = {}      # ip -> [solicitudes, inicio de la ventana]; freno contra envios masivos
EDITABLE = ("name", "mode", "place_id", "website", "tagline", "color")


class Handler(BaseHTTPRequestHandler):
    def send_bytes(self, data, ctype, status=200, cache="no-store", frame="DENY"):
        self.send_response(status)
        self.send_header("Content-Type", ctype)
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("X-Frame-Options", frame)
        self.send_header("Referrer-Policy", "same-origin")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def send_page(self, body, status=200, frame="DENY"):
        self.send_bytes(body.encode("utf-8"), "text/html; charset=utf-8", status, frame=frame)

    def send_landing(self, sent="", error=""):
        page = landing.landing_page((SITE / "demo.mp4").is_file(), (SITE / "panel.jpg").is_file(), bool(sent), error[:200])
        self.send_bytes(page.encode("utf-8"), "text/html; charset=utf-8",
                        cache="no-store" if sent or error else "public, max-age=300")

    def handle_lead(self, form):
        """Solicitud de demostracion desde la landing (publica, sin sesion)."""
        def back(**kw):
            self.redirect("/landing?" + urlencode(kw) + "#contacto")
        if form.get("web"):                       # campo trampa: solo lo rellenan los robots
            return back(enviado="1")
        ip = self.client_address[0]
        count, start = _leads.get(ip, (0, datetime.now()))
        if (datetime.now() - start).total_seconds() > 600:
            count, start = 0, datetime.now()
        if count >= 5:
            return back(error="Recibimos varias solicitudes desde aquí. Inténtalo de nuevo en unos minutos.")
        limits = (("nombre", 80), ("local", 80), ("telefono", 30), ("tipo", 40), ("mensaje", 500), ("pagina", 400))
        f = {k: " ".join(form.get(k, "").split())[:n] for k, n in limits}
        if not f["nombre"] or not f["local"]:
            return back(error="Escribe tu nombre y el nombre de tu local.")
        if len(re.sub(r"\D", "", f["telefono"])) < 7:
            return back(error="Escribe un teléfono o WhatsApp válido, con al menos 7 dígitos.")
        _leads[ip] = [count + 1, start]
        query("INSERT INTO leads (ts, name, place, phone, kind, message, page) VALUES (?,?,?,?,?,?,?)",
              (datetime.now().strftime("%Y-%m-%d %H:%M:%S"), f["nombre"], f["local"], f["telefono"],
               f["tipo"], f["mensaje"], f["pagina"]))
        back(enviado="1")

    def send_media(self, file):
        """Archivo de la landing, con soporte de rangos (iPhone lo exige para reproducir video)."""
        if not file.is_file():
            return self.fail()
        size = file.stat().st_size
        start, end, status = 0, size - 1, 200
        m = re.fullmatch(r"bytes=(\d*)-(\d*)", self.headers.get("Range", ""))
        if m and (m.group(1) or m.group(2)):
            if m.group(1):
                start = int(m.group(1))
                end = min(int(m.group(2)), size - 1) if m.group(2) else size - 1
            else:
                start = max(size - int(m.group(2)), 0)
            if start > end or start >= size:
                self.send_response(416)
                self.send_header("Content-Range", f"bytes */{size}")
                self.send_header("Content-Length", "0")
                return self.end_headers()
            status = 206
        with open(file, "rb") as fh:
            fh.seek(start)
            data = fh.read(end - start + 1)
        self.send_response(status)
        self.send_header("Content-Type", "video/mp4" if file.suffix == ".mp4" else "image/jpeg")
        self.send_header("Accept-Ranges", "bytes")
        if status == 206:
            self.send_header("Content-Range", f"bytes {start}-{end}/{size}")
        self.send_header("Cache-Control", "public, max-age=3600")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)

    def redirect(self, url, status=303, cookie=None, extra=None):
        self.send_response(status)
        self.send_header("Location", url)
        self.send_header("Cache-Control", "no-store")
        if cookie is not None:
            secure = "; Secure" if self.headers.get("X-Forwarded-Proto") == "https" else ""
            age = SESSION_DAYS * 86400 if cookie else 0
            self.send_header("Set-Cookie",
                             f"sid={cookie}; Path=/; HttpOnly; SameSite=Lax; Max-Age={age}{secure}")
        if extra:
            self.send_header("Set-Cookie", extra)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def goto(self, slug="", tab="", path="", **msg):
        """Vuelve al panel tras un cambio, con un aviso opcional (ok=... o error=...)."""
        url = path or (f"/p/{slug}" if slug else "/")
        if msg:
            url += "?" + "&".join(f"{k}={quote(v)}" for k, v in msg.items())
        self.redirect(url + (f"#{tab}" if tab else ""))

    def fail(self, text="No encontrado", status=404):
        self.send_page(ui.message_page(text), status)

    def current_user(self):
        cookie = SimpleCookie(self.headers.get("Cookie", ""))
        return session_user(cookie["sid"].value if "sid" in cookie else "")

    # ----- GET -----

    def do_GET(self):
        url = urlparse(self.path)
        path = url.path
        args = parse_qs(url.query)
        arg = lambda name: args.get(name, [""])[0]
        m = re.fullmatch(r"/r/([a-z0-9-]+)/?", path)
        if m:
            return self.handle_tap(m.group(1), "preview" in args)
        m = re.fullmatch(r"/go/(\d+)", path)
        if m:
            return self.handle_go(int(m.group(1)))
        m = re.fullmatch(r"/c/([a-z0-9-]+)/?", path)
        if m:
            return self.handle_card(m.group(1), arg("m"))
        m = re.fullmatch(r"/logo/([a-z0-9-]+\.(png|jpg|webp))", path)
        if m:
            file = UPLOADS / m.group(1)
            if not file.is_file():
                return self.fail()
            return self.send_bytes(file.read_bytes(), IMAGE_TYPES[m.group(2)], cache="public, max-age=86400")

        m = re.fullmatch(r"/media/(demo\.mp4|demo-poster\.jpg|panel\.jpg)", path)
        if m:
            return self.send_media(SITE / m.group(1))
        m = re.fullmatch(r"/fonts/(bricolage-grotesque-latin(?:-ext)?\.woff2)", path)
        if m:
            file = SITE / "fonts" / m.group(1)
            if not file.is_file():
                return self.fail()
            return self.send_bytes(file.read_bytes(), "font/woff2", cache="public, max-age=31536000, immutable")
        if path == "/demo":
            return self.send_bytes((SITE / "demo.html").read_bytes(), "text/html; charset=utf-8",
                                   cache="public, max-age=300", frame="SAMEORIGIN")
        if path == "/landing":
            return self.send_landing(arg("enviado"), arg("error"))
        m = re.fullmatch(r"/landing-v([12])", path)
        if m:
            return self.send_bytes((SITE / "versiones" / f"landing-v{m.group(1)}.html").read_bytes(),
                                   "text/html; charset=utf-8", cache="public, max-age=300")

        user = self.current_user()
        if path == "/" and not user:
            return self.send_landing(arg("enviado"), arg("error"))
        if path == "/login":
            if user:
                return self.redirect("/")
            return self.send_page(ui.login_page(arg("error")))
        if not user:
            return self.redirect("/login")
        if path == "/":
            if user["role"] != "admin":
                if not user["slug"]:
                    return self.fail("Tu usuario no tiene un restaurante asignado")
                return self.redirect(f"/p/{user['slug']}")
            return self.send_page(ui.overview(user, arg("ok"), arg("error")))
        if path == "/solicitudes":
            if user["role"] != "admin":
                return self.fail("No tienes permiso", 403)
            return self.send_page(ui.leads_page(user, arg("ok"), arg("error")))
        if path == "/cuenta":
            return self.send_page(ui.account(user, arg("ok"), arg("error")))
        m = re.fullmatch(r"/p/([a-z0-9-]+)", path)
        if m:
            rows = query("SELECT * FROM restaurants WHERE slug=?", (m.group(1),))
            if not rows:
                return self.fail()
            if not can_edit(user, m.group(1)):
                return self.fail("No tienes permiso", 403)
            scheme = "https" if self.headers.get("X-Forwarded-Proto") == "https" else "http"
            base = f"{scheme}://" + self.headers.get("Host", f"localhost:{PORT}")
            return self.send_page(ui.detail(user, rows[0], base, arg("ok"), arg("error")))
        self.fail()

    def handle_tap(self, slug, preview=False):
        rows = query("SELECT * FROM restaurants WHERE slug=?", (slug,))
        if not rows:
            return self.fail("Esta tarjeta todavía no está configurada")
        r = rows[0]
        if preview:
            # Vista previa del panel: siempre la pagina, sin contar el toque
            user = self.current_user()
            if user and can_edit(user, slug):
                return self.send_page(ui.public_page(r, preview=True), frame="SAMEORIGIN")
        dest = None if r["mode"] == "page" else destination(r)
        if r["mode"] != "page" and not dest:
            return self.fail("Esta tarjeta todavía no está configurada")
        query("INSERT INTO taps (slug, ts, device) VALUES (?,?,?)",
              (slug, now_str(), device_of(self.headers.get("User-Agent", ""))))
        if dest:
            return self.redirect(dest, 302)
        self.send_page(ui.public_page(r))

    # ----- recompensas: la tarjeta de caja -----

    def card_cookie(self, slug, token):
        """Cookie que recuerda al cliente en este negocio (un año). Vacia = olvidarlo."""
        secure = "; Secure" if self.headers.get("X-Forwarded-Proto") == "https" else ""
        age = 365 * 86400 if token else 0
        return f"c_{slug}={token}; Path=/c/{slug}; HttpOnly; SameSite=Lax; Max-Age={age}{secure}"

    def card_customer(self, slug):
        cookie = SimpleCookie(self.headers.get("Cookie", ""))
        name = f"c_{slug}"
        return customer_by_token(slug, cookie[name].value if name in cookie else "")

    def handle_card(self, slug, flash=""):
        """Toque en la tarjeta de caja: reconoce al cliente y suma su visita segun la regla del negocio."""
        rows = query("SELECT * FROM restaurants WHERE slug=?", (slug,))
        if not rows:
            return self.fail("Esta tarjeta todavía no está configurada")
        r = rows[0]
        cfg = loyalty(r)
        if not cfg["on"]:
            return self.redirect(f"/r/{slug}", 302)
        customer = self.card_customer(slug)
        if not customer:
            return self.send_page(ui.loyalty_join(r, flash))
        if not flash and cfg["mode"] in ("auto", "panel"):
            if add_visit(customer, "ok" if cfg["mode"] == "auto" else "pending"):
                flash = "visita" if cfg["mode"] == "auto" else ""
            elif cfg["mode"] == "auto":
                flash = "hoy"
        self.send_page(ui.loyalty_card(r, customer, stamps_of(customer["id"], cfg["goal"]),
                                       visit_today(customer["id"]), flash))

    def handle_card_post(self, slug, action, form):
        rows = query("SELECT * FROM restaurants WHERE slug=?", (slug,))
        if not rows or not loyalty(rows[0])["on"]:
            return self.fail()
        cfg, back = loyalty(rows[0]), f"/c/{slug}"
        if action == "join":
            if form.get("web"):                    # campo trampa
                return self.redirect(back)
            forwarded = self.headers.get("X-Forwarded-For", "").split(",")[0].strip()
            ip = forwarded if forwarded and "PORT" in os.environ else self.client_address[0]
            count, start = _joins.get(ip, (0, datetime.now()))
            if (datetime.now() - start).total_seconds() > 600:
                count, start = 0, datetime.now()
            if count >= 20:
                return self.redirect(back + "?m=espera")
            phone = clean_phone(form.get("phone", ""))
            if not phone:
                return self.redirect(back + "?m=telefono")
            if not form.get("consent"):
                return self.redirect(back + "?m=acepta")
            _joins[ip] = [count + 1, start]
            token = join_customer(slug, phone, " ".join(form.get("name", "").split())[:40])
            return self.redirect(back, extra=self.card_cookie(slug, token))
        if action == "salir":
            return self.redirect(back, extra=self.card_cookie(slug, ""))
        customer = self.card_customer(slug)
        if not customer:
            return self.redirect(back)
        # Sumar la visita o canjear el premio con el codigo que escribe el personal
        if action == "stamp" and cfg["mode"] != "pin":
            return self.redirect(back)
        check = pin_ok(customer["id"], cfg["pin"], form.get("pin", ""))
        if check is None:
            return self.redirect(back + "?m=espera")
        if not check:
            return self.redirect(back + "?m=codigo")
        if action == "stamp":
            return self.redirect(back + ("?m=visita" if add_visit(customer) else "?m=hoy"))
        return self.redirect(back + ("?m=canjeado" if redeem(customer, cfg["goal"]) else ""))

    def handle_go(self, link_id):
        rows = query("SELECT * FROM links WHERE id=?", (link_id,))
        r = query("SELECT * FROM restaurants WHERE slug=?", (rows[0]["slug"],)) if rows else []
        target = link_target(rows[0], r[0]) if r else None
        if not target:
            return self.fail()
        query("INSERT INTO clicks (link_id, ts) VALUES (?,?)", (link_id, now_str()))
        self.redirect(target, 302)

    # ----- POST -----

    def do_POST(self):
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BODY:
            self.close_connection = True
            return self.fail("El archivo es demasiado grande", 413)
        body = self.rfile.read(length)
        ctype = self.headers.get("Content-Type", "")
        if ctype.startswith("multipart/form-data"):
            form, files = parse_multipart(ctype, body)
        else:
            raw = parse_qs(body.decode("utf-8", "replace"), keep_blank_values=True)
            form, files = {k: v[0] for k, v in raw.items()}, {}
        path = urlparse(self.path).path

        if path == "/solicitud":
            return self.handle_lead(form)
        m = re.fullmatch(r"/c/([a-z0-9-]+)/(join|stamp|redeem|salir)", path)
        if m:
            return self.handle_card_post(m.group(1), m.group(2), form)
        if path == "/login":
            return self.handle_login(form)
        user = self.current_user()
        if not user:
            return self.redirect("/login")
        if not hmac.compare_digest(form.get("csrf", ""), user["csrf"]):
            return self.fail("La sesión del formulario venció. Vuelve al panel e inténtalo de nuevo.", 403)
        admin = user["role"] == "admin"

        if path == "/logout":
            query("DELETE FROM sessions WHERE token=?", (user["token"],))
            return self.redirect("/login", cookie="")

        if path == "/password":
            if not check_pw(form.get("current", ""), user["pw"]):
                return self.goto(path="/cuenta", error="La clave actual no es correcta.")
            if len(form.get("password", "")) < 8:
                return self.goto(path="/cuenta", error="La clave nueva debe tener al menos 8 caracteres.")
            query("UPDATE users SET pw=? WHERE id=?", (hash_pw(form["password"]), user["id"]))
            query("DELETE FROM sessions WHERE user_id=? AND token<>?", (user["id"], user["token"]))
            return self.goto(path="/cuenta", ok="Clave cambiada.")

        # --- solo admin ---
        m = re.fullmatch(r"/solicitud/(\d+)/delete", path)
        if m:
            if not admin:
                return self.fail("No tienes permiso", 403)
            query("DELETE FROM leads WHERE id=?", (int(m.group(1)),))
            return self.goto(path="/solicitudes", ok="Solicitud eliminada.")
        m = re.fullmatch(r"/delete/([a-z0-9-]+)", path)
        if m:
            if not admin:
                return self.fail("No tienes permiso", 403)
            slug = m.group(1)
            rows = query("SELECT * FROM restaurants WHERE slug=?", (slug,))
            if not rows:
                return self.fail()
            remove_logo_file(rows[0])
            query("DELETE FROM clicks WHERE link_id IN (SELECT id FROM links WHERE slug=?)", (slug,))
            query("DELETE FROM links WHERE slug=?", (slug,))
            query("DELETE FROM taps WHERE slug=?", (slug,))
            for table in ("visits", "redemptions", "customers"):
                query(f"DELETE FROM {table} WHERE slug=?", (slug,))
            query("DELETE FROM sessions WHERE user_id IN (SELECT id FROM users WHERE role='owner' AND slug=?)", (slug,))
            query("DELETE FROM users WHERE role='owner' AND slug=?", (slug,))
            query("DELETE FROM restaurants WHERE slug=?", (slug,))
            return self.goto(ok=f"{rows[0]['name']} eliminado.")

        if path == "/add":
            if not admin:
                return self.fail("No tienes permiso", 403)
            fields, error = clean_fields(form)
            if error:
                return self.goto(error=error)
            slug = make_slug(fields[0])
            query("""INSERT INTO restaurants (name, mode, place_id, website, tagline, color, slug)
                     VALUES (?,?,?,?,?,?,?)""", (*fields, slug))
            # Botones iniciales con lo que ya sabemos del restaurante
            if fields[2]:
                add_link(slug, "review", KINDS["review"][1], "")
            if fields[3]:
                add_link(slug, "web", KINDS["web"][1], fields[3])
            return self.goto(slug, "botones", ok="Restaurante creado. Agrega sus botones.")

        m = re.fullmatch(r"/access/([a-z0-9-]+)", path)
        if m:
            slug = m.group(1)
            if not admin:
                return self.fail("No tienes permiso", 403)
            if not query("SELECT 1 FROM restaurants WHERE slug=?", (slug,)):
                return self.fail()
            account, error = clean_account(form)
            if error:
                return self.goto(slug, "acceso", error=error)
            username, password = account
            existing = query("SELECT * FROM users WHERE username=?", (username,))
            if existing and (existing[0]["role"] != "owner" or existing[0]["slug"] != slug):
                return self.goto(slug, "acceso", error="Ese usuario ya existe; elige otro nombre.")
            if existing:
                query("UPDATE users SET pw=? WHERE id=?", (hash_pw(password), existing[0]["id"]))
                query("DELETE FROM sessions WHERE user_id=?", (existing[0]["id"],))
                return self.goto(slug, "acceso", ok=f"Clave de {username} cambiada.")
            query("INSERT INTO users (username, pw, role, slug) VALUES (?,?,'owner',?)",
                  (username, hash_pw(password), slug))
            return self.goto(slug, "acceso", ok=f"Acceso creado para {username}.")

        m = re.fullmatch(r"/user/(\d+)/delete", path)
        if m:
            if not admin:
                return self.fail("No tienes permiso", 403)
            rows = query("SELECT * FROM users WHERE id=? AND role='owner'", (int(m.group(1)),))
            if not rows:
                return self.fail()
            query("DELETE FROM sessions WHERE user_id=?", (rows[0]["id"],))
            query("DELETE FROM users WHERE id=?", (rows[0]["id"],))
            return self.goto(rows[0]["slug"], "acceso", ok=f"Acceso de {rows[0]['username']} quitado.")

        # --- admin o el propio restaurante ---
        m = re.fullmatch(r"/loyalty/([a-z0-9-]+)", path)
        if m:
            slug = m.group(1)
            if not query("SELECT 1 FROM restaurants WHERE slug=?", (slug,)):
                return self.fail()
            if not can_edit(user, slug):
                return self.fail("No tienes permiso", 403)
            fields, error = clean_loyalty(form)
            if error:
                return self.goto(slug, "recompensas", error=error)
            query("UPDATE restaurants SET loy_on=?, loy_goal=?, loy_reward=?, loy_mode=?, loy_pin=? WHERE slug=?",
                  (*fields, slug))
            return self.goto(slug, "recompensas", ok="Recompensas guardadas.")
        m = re.fullmatch(r"/visit/(\d+)/(approve|reject)", path)
        if m:
            rows = query("SELECT * FROM visits WHERE id=? AND status='pending'", (int(m.group(1)),))
            if not rows:
                return self.fail()
            if not can_edit(user, rows[0]["slug"]):
                return self.fail("No tienes permiso", 403)
            approve = m.group(2) == "approve"
            query("UPDATE visits SET status=? WHERE id=?", ("ok" if approve else "no", rows[0]["id"]))
            return self.goto(rows[0]["slug"], "recompensas", ok="Visita confirmada." if approve else "Visita rechazada.")
        m = re.fullmatch(r"/customer/(\d+)/(redeem|delete)", path)
        if m:
            rows = query("SELECT * FROM customers WHERE id=?", (int(m.group(1)),))
            if not rows:
                return self.fail()
            customer = rows[0]
            if not can_edit(user, customer["slug"]):
                return self.fail("No tienes permiso", 403)
            if m.group(2) == "delete":
                delete_customer(customer["id"])
                return self.goto(customer["slug"], "recompensas", ok="Cliente borrado.")
            r = query("SELECT * FROM restaurants WHERE slug=?", (customer["slug"],))[0]
            if redeem(customer, loyalty(r)["goal"]):
                return self.goto(customer["slug"], "recompensas", ok="Premio canjeado.")
            return self.goto(customer["slug"], "recompensas", error="Ese cliente todavía no completa sus visitas.")
        m = re.fullmatch(r"/(edit|links|logo)/([a-z0-9-]+)(?:/(add|remove))?", path)
        if m:
            action, slug, sub = m.groups()
            rows = query("SELECT * FROM restaurants WHERE slug=?", (slug,))
            if not rows:
                return self.fail()
            if not can_edit(user, slug):
                return self.fail("No tienes permiso", 403)
            r = rows[0]
            if action == "edit" and not sub:
                # Cada pestaña envia solo sus campos; el resto conserva su valor
                tab = form.get("tab") if form.get("tab") in ui.TABS else "apariencia"
                merged = {k: r[k] for k in EDITABLE}
                merged.update({k: v for k, v in form.items() if k in EDITABLE})
                fields, error = clean_fields(merged)
                if error:
                    return self.goto(slug, tab, error=error)
                query("""UPDATE restaurants SET name=?, mode=?, place_id=?, website=?,
                         tagline=?, color=? WHERE slug=?""", (*fields, slug))
                return self.goto(slug, tab, ok="Cambios guardados.")
            if action == "links" and sub == "add":
                link, error = clean_link(form, r)
                if error:
                    return self.goto(slug, "botones", error=error)
                add_link(slug, *link)
                return self.goto(slug, "botones", ok="Botón agregado.")
            if action == "logo" and sub == "remove":
                remove_logo_file(r)
                query("UPDATE restaurants SET logo='' WHERE slug=?", (slug,))
                return self.goto(slug, "apariencia", ok="Logo quitado.")
            if action == "logo" and not sub:
                data = files.get("logo", b"")
                ext = image_ext(data)
                if not data:
                    return self.goto(slug, "apariencia", error="Elige una imagen para subir.")
                if len(data) > MAX_LOGO:
                    return self.goto(slug, "apariencia", error="El logo pesa más de 2 MB.")
                if not ext:
                    return self.goto(slug, "apariencia", error="El logo debe ser una imagen PNG, JPG o WebP.")
                UPLOADS.mkdir(exist_ok=True)
                name = f"{slug}-{secrets.token_hex(6)}.{ext}"
                (UPLOADS / name).write_bytes(data)
                remove_logo_file(r)
                query("UPDATE restaurants SET logo=? WHERE slug=?", ("/logo/" + name, slug))
                return self.goto(slug, "apariencia", ok="Logo actualizado.")
            return self.fail()

        m = re.fullmatch(r"/link/(\d+)/(save|up|delete)", path)
        if m:
            link_id, action = int(m.group(1)), m.group(2)
            rows = query("SELECT * FROM links WHERE id=?", (link_id,))
            if not rows:
                return self.fail()
            slug = rows[0]["slug"]
            if not can_edit(user, slug):
                return self.fail("No tienes permiso", 403)
            if action == "delete":
                query("DELETE FROM clicks WHERE link_id=?", (link_id,))
                query("DELETE FROM links WHERE id=?", (link_id,))
                return self.goto(slug, "botones", ok="Botón quitado.")
            if action == "up":
                order = links_of(slug)
                i = [l["id"] for l in order].index(link_id)
                if i > 0:
                    prev = order[i - 1]
                    query("UPDATE links SET position=? WHERE id=?", (prev["position"], link_id))
                    query("UPDATE links SET position=? WHERE id=?", (rows[0]["position"], prev["id"]))
                return self.goto(slug, "botones")
            r = query("SELECT * FROM restaurants WHERE slug=?", (slug,))[0]
            link, error = clean_link(form, r)
            if error:
                return self.goto(slug, "botones", error=error)
            query("UPDATE links SET kind=?, label=?, url=? WHERE id=?", (*link, link_id))
            return self.goto(slug, "botones", ok="Botón guardado.")

        self.fail()

    def handle_login(self, form):
        ip = self.client_address[0]
        if login_blocked(ip):
            return self.redirect("/login?error=" + quote("Demasiados intentos. Espera 10 minutos."))
        rows = query("SELECT * FROM users WHERE username=?", (form.get("username", "").strip().lower(),))
        # Se calcula el hash aunque el usuario no exista, para no delatarlo por el tiempo
        stored = rows[0]["pw"] if rows else hash_pw("x", b"0" * 16)
        if not check_pw(form.get("password", ""), stored) or not rows:
            login_failed(ip)
            return self.redirect("/login?error=" + quote("Usuario o clave incorrectos."))
        _fails.pop(ip, None)
        self.redirect("/", cookie=new_session(rows[0]["id"]))

    def log_message(self, fmt, *args):
        sys.stderr.write("%s  %s\n" % (datetime.now().strftime("%H:%M:%S"), fmt % args))


def lan_ip():
    import socket
    from contextlib import closing
    try:
        with closing(socket.socket(socket.AF_INET, socket.SOCK_DGRAM)) as s:
            s.connect(("10.255.255.255", 1))
            return s.getsockname()[0]
    except OSError:
        return "127.0.0.1"


if __name__ == "__main__":
    new_password = init_db()
    if "--reset-admin" in sys.argv:
        new_password = new_password or reset_admin()
        print(f"Usuario: admin   Clave nueva: {new_password}", flush=True)
        sys.exit(0)
    if new_password and os.environ.get("NFC_ADMIN_PASSWORD"):
        print("Usuario inicial: admin   Clave: la de NFC_ADMIN_PASSWORD", flush=True)
    elif new_password:
        print(f"Usuario inicial: admin   Clave: {new_password}   (cambiala al entrar)", flush=True)
    lan = "--lan" in sys.argv or "PORT" in os.environ
    # En Windows, reutilizar la direccion deja arrancar dos copias en el mismo puerto
    # y las peticiones se reparten entre la vieja y la nueva; mejor que la segunda falle.
    ThreadingHTTPServer.allow_reuse_address = os.name != "nt"
    try:
        server = ThreadingHTTPServer(("0.0.0.0" if lan else "127.0.0.1", PORT), Handler)
    except OSError:
        sys.exit(f"El puerto {PORT} ya esta en uso: hay otra copia del panel abierta. Cierrala primero.")
    print(f"Panel: http://localhost:{PORT}", flush=True)
    if lan:
        print(f"Desde un telefono en la misma WiFi: http://{lan_ip()}:{PORT}", flush=True)
    print("Ctrl+C para detener.", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
