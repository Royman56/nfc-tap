"""Datos y reglas de negocio de nfc-tap (sin HTML ni servidor)."""
import hashlib
import hmac
import os
import re
import secrets
import sqlite3
import unicodedata
from contextlib import closing
from datetime import datetime, timedelta
from pathlib import Path
from urllib.parse import quote

# En un hosting, NFC_DATA apunta al disco persistente y PORT lo pone el proveedor
DATA = Path(os.environ.get("NFC_DATA") or Path(__file__).parent)
DB = DATA / "nfc.db"
UPLOADS = DATA / "uploads"
PORT = int(os.environ.get("PORT") or 8765)
REVIEW_URL = "https://search.google.com/local/writereview?placeid="
DEFAULT_COLOR = "#0b6e4f"
SESSION_DAYS = 14
MAX_BODY = 3 * 1024 * 1024      # tope de cualquier envio al servidor
MAX_LOGO = 2 * 1024 * 1024
LOGIN_TRIES, LOGIN_WINDOW = 8, 600   # intentos fallidos por IP cada 10 min
IMAGE_TYPES = {"png": "image/png", "jpg": "image/jpeg", "webp": "image/webp"}

# tipo de boton -> (icono, texto por defecto)
KINDS = {
    "review": ("⭐", "Déjanos tu reseña en Google"),
    "menu": ("🍽️", "Ver el menú"),
    "instagram": ("📸", "Instagram"),
    "facebook": ("👍", "Facebook"),
    "tiktok": ("🎵", "TikTok"),
    "whatsapp": ("💬", "WhatsApp"),
    "phone": ("📞", "Llamar"),
    "maps": ("📍", "Cómo llegar"),
    "web": ("🌐", "Sitio web"),
    "other": ("🔗", "Enlace"),
}
# como se confirma cada visita del programa de recompensas
LOY_MODES = {
    "auto": "Automática al tocar",
    "pin": "Con código del negocio",
    "panel": "Con aprobación desde el panel",
}
INACTIVE_DAYS = 30   # dias sin volver a partir de los cuales un cliente cuenta como inactivo
MODES = {
    "page": "Página con opciones",
    "review": "Directo a reseña Google",
    "web": "Directo al sitio web",
}


# ---------- base de datos ----------

def query(sql, args=()):
    with closing(sqlite3.connect(DB)) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute(sql, args).fetchall()
        con.commit()
        return rows


def now_str():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def init_db():
    """Crea las tablas. Devuelve la clave inicial de admin si acaba de crearlo."""
    query("""CREATE TABLE IF NOT EXISTS restaurants (
        slug TEXT PRIMARY KEY, name TEXT NOT NULL,
        mode TEXT NOT NULL DEFAULT 'review',
        place_id TEXT NOT NULL DEFAULT '', website TEXT NOT NULL DEFAULT '')""")
    query("""CREATE TABLE IF NOT EXISTS taps (
        id INTEGER PRIMARY KEY, slug TEXT NOT NULL,
        ts TEXT NOT NULL, device TEXT NOT NULL)""")
    query("""CREATE TABLE IF NOT EXISTS links (
        id INTEGER PRIMARY KEY, slug TEXT NOT NULL, kind TEXT NOT NULL,
        label TEXT NOT NULL, url TEXT NOT NULL DEFAULT '', position INTEGER NOT NULL)""")
    query("""CREATE TABLE IF NOT EXISTS clicks (
        id INTEGER PRIMARY KEY, link_id INTEGER NOT NULL, ts TEXT NOT NULL)""")
    query("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY, username TEXT NOT NULL UNIQUE, pw TEXT NOT NULL,
        role TEXT NOT NULL, slug TEXT NOT NULL DEFAULT '')""")
    query("""CREATE TABLE IF NOT EXISTS leads (
        id INTEGER PRIMARY KEY, ts TEXT NOT NULL, name TEXT NOT NULL, place TEXT NOT NULL, phone TEXT NOT NULL,
        kind TEXT NOT NULL DEFAULT '', message TEXT NOT NULL DEFAULT '', page TEXT NOT NULL DEFAULT '')""")
    query("""CREATE TABLE IF NOT EXISTS sessions (
        token TEXT PRIMARY KEY, user_id INTEGER NOT NULL,
        csrf TEXT NOT NULL, expires TEXT NOT NULL)""")
    # recompensas: clientes identificados por telefono, visitas selladas en caja y premios canjeados
    query("""CREATE TABLE IF NOT EXISTS customers (
        id INTEGER PRIMARY KEY, slug TEXT NOT NULL, phone TEXT NOT NULL, name TEXT NOT NULL DEFAULT '',
        token TEXT NOT NULL, created TEXT NOT NULL, UNIQUE(slug, phone))""")
    query("""CREATE TABLE IF NOT EXISTS visits (
        id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL, slug TEXT NOT NULL,
        ts TEXT NOT NULL, status TEXT NOT NULL)""")
    query("""CREATE TABLE IF NOT EXISTS redemptions (
        id INTEGER PRIMARY KEY, customer_id INTEGER NOT NULL, slug TEXT NOT NULL, ts TEXT NOT NULL)""")
    have = {c["name"] for c in query("PRAGMA table_info(restaurants)")}
    for col in ("tagline", "color", "logo", "loy_on", "loy_goal", "loy_reward", "loy_mode", "loy_pin"):
        if col not in have:
            query(f"ALTER TABLE restaurants ADD COLUMN {col} TEXT NOT NULL DEFAULT ''")

    if not query("SELECT 1 FROM restaurants LIMIT 1"):
        # Place ID de ejemplo de la documentacion de Google (oficina de Sydney)
        query("INSERT INTO restaurants (slug, name, mode, place_id, website) VALUES (?,?,?,?,?)",
              ("restaurante-demo", "Restaurante Demo", "review",
               "ChIJN1t_tDeuEmsRUsoyG83frY4", "https://example.com"))
    # El demo estrena la pagina de opciones con botones de ejemplo
    demo = query("SELECT * FROM restaurants WHERE slug='restaurante-demo'")
    if demo and not query("SELECT 1 FROM links WHERE slug='restaurante-demo'"):
        query("UPDATE restaurants SET mode='page', tagline=? WHERE slug='restaurante-demo'",
              ("Gracias por visitarnos",))
        for kind, url in (("review", ""), ("menu", "https://example.com/menu"),
                          ("instagram", "https://instagram.com/"),
                          ("whatsapp", "https://wa.me/10000000000"),
                          ("maps", "https://maps.google.com/")):
            add_link("restaurante-demo", kind, KINDS[kind][1], url)

    if not query("SELECT 1 FROM users WHERE role='admin'"):
        return reset_admin()
    return None


def add_link(slug, kind, label, url):
    pos = query("SELECT COALESCE(MAX(position),0)+1 p FROM links WHERE slug=?", (slug,))[0]["p"]
    query("INSERT INTO links (slug, kind, label, url, position) VALUES (?,?,?,?,?)",
          (slug, kind, label, url, pos))


def links_of(slug):
    return query("SELECT * FROM links WHERE slug=? ORDER BY position, id", (slug,))


# ---------- usuarios y sesiones ----------

def hash_pw(password, salt=None):
    salt = salt or secrets.token_bytes(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000)
    return salt.hex() + "$" + digest.hex()


def check_pw(password, stored):
    try:
        salt = bytes.fromhex(stored.split("$")[0])
    except ValueError:
        return False
    return hmac.compare_digest(hash_pw(password, salt), stored)


def token_hash(token):
    return hashlib.sha256(token.encode()).hexdigest()


def new_session(user_id):
    query("DELETE FROM sessions WHERE expires<?", (now_str(),))
    token = secrets.token_urlsafe(32)
    expires = (datetime.now() + timedelta(days=SESSION_DAYS)).strftime("%Y-%m-%d %H:%M:%S")
    query("INSERT INTO sessions (token, user_id, csrf, expires) VALUES (?,?,?,?)",
          (token_hash(token), user_id, secrets.token_urlsafe(24), expires))
    return token


def session_user(token):
    if not token:
        return None
    rows = query("""SELECT u.id, u.username, u.pw, u.role, u.slug, s.csrf, s.token
                    FROM sessions s JOIN users u ON u.id=s.user_id
                    WHERE s.token=? AND s.expires>?""", (token_hash(token), now_str()))
    return rows[0] if rows else None


def reset_admin():
    """Crea el usuario admin o le pone una clave nueva. Devuelve la clave."""
    # En un hosting sin disco persistente la base se recrea al reiniciar: NFC_ADMIN_PASSWORD mantiene la misma clave
    password = os.environ.get("NFC_ADMIN_PASSWORD") or secrets.token_urlsafe(9)
    if query("SELECT 1 FROM users WHERE username='admin'"):
        query("UPDATE users SET pw=?, role='admin', slug='' WHERE username='admin'", (hash_pw(password),))
        query("DELETE FROM sessions WHERE user_id=(SELECT id FROM users WHERE username='admin')")
    else:
        query("INSERT INTO users (username, pw, role) VALUES ('admin', ?, 'admin')", (hash_pw(password),))
    return password


def can_edit(user, slug):
    return user["role"] == "admin" or user["slug"] == slug


_fails = {}   # ip -> [intentos, inicio de la ventana]


def login_blocked(ip):
    count, start = _fails.get(ip, (0, datetime.now()))
    if (datetime.now() - start).total_seconds() > LOGIN_WINDOW:
        _fails.pop(ip, None)
        return False
    return count >= LOGIN_TRIES


def login_failed(ip):
    count, start = _fails.get(ip, (0, datetime.now()))
    _fails[ip] = [count + 1, start]


# ---------- logica ----------

def make_slug(name):
    text = unicodedata.normalize("NFKD", name).encode("ascii", "ignore").decode()
    base = re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-") or "restaurante"
    slug, n = base, 2
    while query("SELECT 1 FROM restaurants WHERE slug=?", (slug,)):
        slug, n = f"{base}-{n}", n + 1
    return slug


def review_url(r):
    return REVIEW_URL + quote(r["place_id"], safe="") if r["place_id"] else None


def destination(r):
    """Destino cuando la tarjeta salta directo (modos 'review' y 'web')."""
    if r["mode"] == "review":
        return review_url(r)
    return r["website"] or None


def link_target(link, r):
    if link["url"]:
        return link["url"]
    return review_url(r) if link["kind"] == "review" else None


def device_of(user_agent):
    ua = user_agent.lower()
    if "iphone" in ua or "ipad" in ua:
        return "iPhone"
    if "android" in ua:
        return "Android"
    return "Otro"


def clean_fields(form):
    """Valida los datos del restaurante. Devuelve (campos, error)."""
    name = form.get("name", "").strip()[:80]
    mode = form.get("mode", "page")
    place_id = form.get("place_id", "").strip()
    website = form.get("website", "").strip()
    tagline = form.get("tagline", "").strip()[:120]
    color = form.get("color", "").strip()
    if not name:
        return None, "Falta el nombre del restaurante."
    if mode not in MODES:
        return None, "Destino no válido."
    if website and not re.match(r"^https?://", website, re.I):
        website = "https://" + website
    if not re.fullmatch(r"#[0-9a-fA-F]{6}", color):
        color = DEFAULT_COLOR
    if place_id and not re.fullmatch(r"[A-Za-z0-9_-]+", place_id):
        return None, "El Place ID solo lleva letras, números, guiones y guion bajo."
    if mode == "review" and not place_id:
        return None, "Para enviar directo a reseñas hace falta el Place ID de Google."
    if mode == "web" and not website:
        return None, "Para enviar directo al sitio web hace falta la URL."
    return (name, mode, place_id, website, tagline, color), None


def clean_link(form, r):
    """Valida un boton. Devuelve ((kind, label, url), error)."""
    kind = form.get("kind", "other")
    if kind not in KINDS:
        kind = "other"
    label = form.get("label", "").strip()[:60] or KINDS[kind][1]
    url = form.get("url", "").strip()
    if not url:
        if kind != "review":
            return None, "Falta el enlace del botón."
        if not r["place_id"]:
            return None, "Para el botón de reseña pon el Place ID del restaurante o pega el enlace."
    else:
        digits = re.sub(r"[\s()+.-]", "", url)
        if kind == "phone" and digits.isdigit():
            url = "tel:" + ("+" if url.startswith("+") else "") + digits
        elif kind == "whatsapp" and digits.isdigit():
            url = "https://wa.me/" + digits
        elif not re.match(r"^(https?://|tel:|mailto:)", url, re.I):
            url = "https://" + url
    return (kind, label, url), None


def clean_account(form):
    """Valida usuario y clave. Devuelve ((username, password), error)."""
    username = form.get("username", "").strip().lower()
    password = form.get("password", "")
    if not re.fullmatch(r"[a-z0-9._-]{3,30}", username):
        return None, "El usuario lleva de 3 a 30 letras minúsculas, números, punto o guion."
    if len(password) < 8:
        return None, "La clave debe tener al menos 8 caracteres."
    return (username, password), None


# ---------- recompensas ----------

def loyalty(r):
    """Configuracion del programa de recompensas de un negocio."""
    goal = int(r["loy_goal"]) if (r["loy_goal"] or "").isdigit() else 5
    return {"on": r["loy_on"] == "1", "goal": goal, "reward": r["loy_reward"] or "Un premio",
            "mode": r["loy_mode"] if r["loy_mode"] in LOY_MODES else "auto", "pin": r["loy_pin"] or ""}


def clean_loyalty(form):
    """Valida la configuracion de recompensas. Devuelve ((on, goal, reward, mode, pin), error)."""
    on = "1" if form.get("loy_on") else ""
    goal = form.get("loy_goal", "").strip()
    reward = " ".join(form.get("loy_reward", "").split())[:80]
    mode = form.get("loy_mode", "auto")
    pin = form.get("loy_pin", "").strip()
    if not goal.isdigit() or not 2 <= int(goal) <= 20:
        return None, "El premio se da cada 2 a 20 visitas."
    if mode not in LOY_MODES:
        return None, "Forma de confirmar no válida."
    if on and not reward:
        return None, "Escribe cuál es el premio, por ejemplo «20% de descuento»."
    if pin and not re.fullmatch(r"\d{4,6}", pin):
        return None, "El código del negocio lleva de 4 a 6 números."
    if mode == "pin" and not pin:
        return None, "Para confirmar con código hace falta escribir el código del negocio."
    return (on, str(int(goal)), reward, mode, pin), None


def clean_phone(text):
    """Deja el telefono en digitos con codigo de pais. Un celular colombiano de 10 digitos recibe el 57."""
    digits = re.sub(r"\D", "", text or "")
    if len(digits) == 10 and digits.startswith("3"):
        digits = "57" + digits
    return digits if 7 <= len(digits) <= 15 else None


def join_customer(slug, phone, name):
    """Crea el cliente o lo reconoce por su telefono. Devuelve el token para su cookie."""
    token = secrets.token_urlsafe(24)
    if query("SELECT 1 FROM customers WHERE slug=? AND phone=?", (slug, phone)):
        if name:
            query("UPDATE customers SET name=? WHERE slug=? AND phone=?", (name, slug, phone))
        query("UPDATE customers SET token=? WHERE slug=? AND phone=?", (token_hash(token), slug, phone))
    else:
        query("INSERT INTO customers (slug, phone, name, token, created) VALUES (?,?,?,?,?)",
              (slug, phone, name, token_hash(token), now_str()))
    return token


def customer_by_token(slug, token):
    rows = query("SELECT * FROM customers WHERE slug=? AND token=?", (slug, token_hash(token))) if token else []
    return rows[0] if rows else None


def stamps_of(customer_id, goal):
    """Sellos disponibles: visitas confirmadas menos las ya gastadas en premios."""
    n = query("SELECT COUNT(*) c FROM visits WHERE customer_id=? AND status='ok'", (customer_id,))[0]["c"]
    used = query("SELECT COUNT(*) c FROM redemptions WHERE customer_id=?", (customer_id,))[0]["c"]
    return max(n - used * goal, 0)


def visit_today(customer_id):
    """La visita de hoy ('ok' o 'pending') si ya existe: solo se sella una por dia."""
    rows = query("""SELECT * FROM visits WHERE customer_id=? AND substr(ts,1,10)=? AND status IN ('ok','pending')
                    ORDER BY id DESC LIMIT 1""", (customer_id, now_str()[:10]))
    return rows[0] if rows else None


def add_visit(customer, status="ok"):
    if visit_today(customer["id"]):
        return False
    query("INSERT INTO visits (customer_id, slug, ts, status) VALUES (?,?,?,?)",
          (customer["id"], customer["slug"], now_str(), status))
    return True


def redeem(customer, goal):
    """Gasta un premio si el cliente tiene los sellos. Devuelve si se canjeo."""
    if stamps_of(customer["id"], goal) < goal:
        return False
    query("INSERT INTO redemptions (customer_id, slug, ts) VALUES (?,?,?)",
          (customer["id"], customer["slug"], now_str()))
    return True


def delete_customer(customer_id):
    query("DELETE FROM visits WHERE customer_id=?", (customer_id,))
    query("DELETE FROM redemptions WHERE customer_id=?", (customer_id,))
    query("DELETE FROM customers WHERE id=?", (customer_id,))


_pin_fails = {}   # id de cliente -> [intentos, inicio de la ventana]


def pin_ok(customer_id, pin, typed):
    """Compara el codigo del negocio. Devuelve True, False o None si hay demasiados intentos."""
    count, start = _pin_fails.get(customer_id, (0, datetime.now()))
    if (datetime.now() - start).total_seconds() > 600:
        count, start = 0, datetime.now()
    if count >= 5:
        return None
    if pin and hmac.compare_digest(pin.encode(), (typed or "").strip().encode()):
        _pin_fails.pop(customer_id, None)
        return True
    _pin_fails[customer_id] = [count + 1, start]
    return False


def text_on(color):
    """Color de texto legible sobre el color del restaurante."""
    r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
    return "#111111" if (0.299 * r + 0.587 * g + 0.114 * b) > 160 else "#ffffff"


def image_ext(data):
    """Tipo real de la imagen segun sus primeros bytes (no segun el nombre)."""
    if data[:8] == b"\x89PNG\r\n\x1a\n":
        return "png"
    if data[:3] == b"\xff\xd8\xff":
        return "jpg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "webp"
    return None


def remove_logo_file(r):
    m = re.fullmatch(r"/logo/([a-z0-9-]+\.(?:png|jpg|webp))", r["logo"] or "")
    if m:
        (UPLOADS / m.group(1)).unlink(missing_ok=True)


def parse_multipart(ctype, body):
    """Devuelve (campos de texto, archivos) de un envio multipart/form-data."""
    form, files = {}, {}
    m = re.search(r'boundary="?([^";]+)"?', ctype)
    if not m:
        return form, files
    for part in body.split(b"--" + m.group(1).encode())[1:]:
        if part.startswith(b"--"):
            break
        head, sep, data = part.partition(b"\r\n\r\n")
        if not sep:
            continue
        if data.endswith(b"\r\n"):
            data = data[:-2]
        head = head.decode("utf-8", "replace")
        name = re.search(r'(?<![a-z])name="([^"]*)"', head)
        if not name:
            continue
        if 'filename="' in head:
            files[name.group(1)] = data
        else:
            form[name.group(1)] = data.decode("utf-8", "replace")
    return form, files
