# nfc-tap

Enlaces dinámicos para tarjetas y stickers NFC de restaurantes.

Cada tag se graba una sola vez con `http://DOMINIO/r/<codigo>`. Al tocarlo, el
teléfono abre en el navegador lo que el restaurante tenga configurado: una
página con botones (reseña en Google, menú, redes, WhatsApp...) o un salto
directo a la reseña o al sitio web. El destino se cambia desde el panel sin
volver a grabar el tag, y el panel cuenta toques y clics por botón.

## Ejecutar

Solo requiere Python 3 (sin dependencias).

    python app.py          # solo este PC: http://localhost:8765
    python app.py --lan    # también teléfonos en la misma WiFi

Los datos se guardan en `nfc.db` (SQLite), que se crea solo al arrancar, y los
logos en `uploads/`.

## Usuarios

El panel pide usuario y clave.

- **admin**: ve todos los restaurantes, los crea y elimina, y da acceso a cada
  restaurante desde "Acceso del restaurante".
- **restaurante**: solo ve y edita el suyo (botones, apariencia, logo).

La primera vez que arranca crea el usuario `admin` y muestra su clave en la
consola. Si se pierde:

    python app.py --reset-admin

## Hosting

Variables de entorno opcionales: `PORT` (puerto que asigna el proveedor) y
`NFC_DATA` (carpeta persistente para `nfc.db` y `uploads/`). Debe ir detrás de
HTTPS; el proxy tiene que enviar `X-Forwarded-Proto: https`.

## Rutas

| Ruta | Qué hace |
|---|---|
| `/` | Panel del admin: indicadores y lista de restaurantes |
| `/p/<codigo>` | Un restaurante: resumen, botones, apariencia, tarjeta NFC y acceso |
| `/cuenta` | Cambio de clave |
| `/r/<codigo>` | Lo que abre el tag: cuenta el toque y muestra la página o redirige |
| `/go/<id>` | Clic en un botón: cuenta el clic y redirige |

## Código

- `core.py`: base de datos, usuarios y reglas de negocio
- `ui.py`: HTML y estilos del panel y de la página pública
- `app.py`: servidor y rutas

## Pendiente para producción

- Dominio y hosting públicos con HTTPS
- Copias de seguridad de `nfc.db`
