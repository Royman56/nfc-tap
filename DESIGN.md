# Diseño del panel

Dashboard clásico: barra lateral oscura, tarjetas de indicadores, gráfica de área y tabla. Aplica al panel con sesión y al login, todo en `ui.py`. (El 2026-12-30 se probó un estilo «comanda de cocina» y el usuario lo descartó; no volver a él.) La página pública del tag usa el color de marca de cada restaurante.

## Color

| Token | Valor | Uso |
|---|---|---|
| `--bg` | `#f4f4f1` | Fondo de página |
| `--surface` | `#fff` | Tarjetas y campos |
| `--ink` / `--side` | `#14161c` | Texto, barra lateral, botón principal, indicador destacado |
| `--mut` | `#646876` | Texto secundario |
| `--line` | `#e7e6e1` | Bordes |
| `--acc` | `#f2591a` | Único acento: gráficas, pestaña e ítem activos, foco, logo |
| `--ok` / `--warn` / `--bad` | verde / ámbar / rojo | Solo estados y avisos |

El naranja no lleva texto encima salvo el logo; los botones principales son de tinta.

## Piezas

- **Indicador (`kpi()`)**: etiqueta, icono, cifra de 32 px, pie con comparación. El primero de cada fila va en tinta (`hero`).
- **Gráfica (`chart()`)**: área naranja de 14 días, punto de hoy resaltado, valor al pasar el cursor.
- **Barra (`hbar()`)**: ranking de botones y teléfonos.
- **Estado (`status()`)**: «Activa» (verde), «Sin toques hace N días» (ámbar, desde 7 días), «Sin estrenar» (gris).
- **Tarjeta (`.card`)**: radio 14 px, borde fino y sombra muy suave. Controles con radio 10 px y 40 px de alto.
- **Iconos**: SVG de trazo en `ICONS`. Sin emojis en el panel.

## Tipografía y movimiento

Sans de sistema (`Segoe UI Variable`), cifras con `tabular-nums`. Movimiento solo de respuesta: `scale(.97)` al presionar, diálogo y aviso que entran en 200–220 ms con `cubic-bezier(0.23,1,0.32,1)`; transiciones por propiedad; sin desplazamientos con `prefers-reduced-motion`.

## Reglas

Sin fuentes ni scripts externos salvo la librería del QR. Texto en español: «toque» = acercar el teléfono, «clic» = pulsar un botón.
