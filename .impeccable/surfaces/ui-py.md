---
version: 1
slug: "ui-py"
primary_target: "ui.py"
related_targets: []
---

# Panel de administración (ui.py)

Scope: todas las pantallas con sesión iniciada (inicio del admin, restaurante, cuenta, login). La página pública del tag queda fuera.
Mode: Operate.
Audience: administrador en computador (principal); dueño del restaurante en teléfono.
Job: ver si cada tarjeta se está usando y cambiar lo que abre, en pocos clics.
Constraints: HTML generado en servidor, sin framework ni fuentes externas; español; un solo tema claro.
Open decisions: nombre definitivo del producto; iconografía de la página pública.

## Direction contract

- **THESIS:** Cada restaurante es una comanda: un ticket con sus cifras en líneas, alineadas por puntos guía. Rechaza el panel de tarjetas con indicador gigante y gráfica de relleno.
- **OWN-WORLD:** Tickets de papel blanco sobre un mostrador gris cálido, barra de tinta negra, rojo de sello solo para la acción principal y las alertas. Líneas de corte punteadas, borde inferior dentado, sello girado para el estado, puntos guía entre etiqueta y cifra. Una sola sans de sistema con cifras tabulares.
- **STORY:** El administrador ve de un vistazo qué tarjetas se usan y cuál lleva días sin toques; entra a un restaurante y cambia un botón sin regrabar nada. El dueño confirma que su tarjeta funciona y edita sus enlaces.
- **FIRST VIEWPORT:** Barra negra superior con marca y navegación; título y «Nuevo restaurante» en rojo a la derecha; fila de totales del día sobre una regla negra; debajo, rejilla de comandas, una por restaurante, con sus clics por botón en líneas punteadas, toques de hoy en grande y sello de estado.
- **FORM:** Comanda de cocina. seed:f00c38144effc42e; tarjeta elegida por el usuario en la página de decisión (pick, primero de la lista propia, no la asignada en posición 3).
- **FINISH:** "unreviewed and undocumented is unfinished; this build ends with the finish review, the verdict, DESIGN.md, and every shipping raster carrying its provenance"

Signature move: los puntos guía (etiqueta ····· cifra) y el sello de estado.
Motion grammar: respuesta al presionar, entrada breve de aviso y diálogo; nada decorativo.
