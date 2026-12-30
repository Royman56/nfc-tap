# Product

<!-- impeccable:product-schema 1 -->

## Platform

web

## Users

- **Equipo administrador (primario, en computador).** Vende e instala tarjetas y stickers NFC en restaurantes. Da de alta cada restaurante, arma sus botones, graba el tag, entrega el acceso y vigila que todos sigan recibiendo toques.
- **Dueño o encargado del restaurante (secundario, en teléfono).** Entra de vez en cuando, entre tareas del local, a ver si la tarjeta le está funcionando y a cambiar un enlace, el menú o sus redes. No es técnico.
- **Comensal.** No usa el panel: solo ve la página pública que abre el tag.

La prioridad entre administrador y dueño fue delegada por el usuario ("¿cuál me recomiendas?"); se eligió ambos, con el administrador en computador como caso principal y el dueño en teléfono como caso que debe funcionar igual de bien.

## Product Purpose

Un tag NFC se graba una sola vez con un enlace corto. Al tocarlo, el teléfono del comensal abre en el navegador, sin instalar nada, lo que el restaurante tenga configurado: una página con botones (reseña en Google, menú, redes, WhatsApp, cómo llegar) o un salto directo a la reseña o al sitio web. El panel permite cambiar ese destino sin regrabar el tag y mide toques y clics.

Éxito para el restaurante: más reseñas en Google y más visitas a su menú y redes. Éxito para el negocio: restaurantes que siguen pagando porque ven que la tarjeta se usa.

## Positioning

El destino del tag vive en el servidor, no en el tag: se cambia cuando se quiera y cada toque queda medido. Un tag grabado con el enlace final no puede hacer ninguna de las dos cosas.

## Operating Context

- El administrador trabaja en escritorio con varios restaurantes a la vez y graba tags con la app NFC Tools del teléfono.
- El dueño entra desde el teléfono, con poca atención disponible.
- Al abrir el panel, el dueño necesita responder dos cosas: si la tarjeta le está funcionando (toques y clics) y cómo cambiar sus botones. Ambas deben quedar a la vista y a un clic.

## Capabilities and Constraints

- Roles: `admin` (todos los restaurantes, altas, bajas y accesos) y `restaurante` (solo el suyo).
- Por restaurante: botones ordenables de diez tipos, nombre, frase, color de marca, logo, modo de la tarjeta (página con opciones, directo a reseña, directo a sitio web), Place ID de Google, enlace y QR del tag, usuarios con acceso.
- Métricas: toques por día, clics por botón, tipo de teléfono.
- Términos: "toque" (un tag leído), "clic" (un botón pulsado en la página), "tarjeta" (tag NFC, sea tarjeta o sticker).
- Python sin dependencias, HTML generado en el servidor, sin framework de frontend ni paso de compilación. Sin fuentes ni scripts externos salvo la librería del QR.
- Interfaz en español.
- Sin decidir: dominio y hosting públicos, precios, nombre definitivo.

## Brand Commitments

- Nombre provisional: **NFC Tap**. Se mantiene hasta que haya nombre definitivo.
- No hay logo, tipografía ni colores comprometidos.

## Evidence on Hand

- Un restaurante de demostración (`restaurante-demo`) con un sticker físico grabado y toques reales de prueba.
- No hay clientes, testimonios, cifras de resultados ni precios: no inventarlos.

## Product Principles

1. El dueño no es técnico: cada pantalla dice qué pasa al tocar la tarjeta, en sus palabras.
2. La medición es la prueba de valor: los números de toques y clics van primero.
3. Cambiar un destino debe ser más rápido que explicarlo.
4. El panel nunca rompe una tarjeta ya instalada: las acciones que lo harían piden confirmación.

## Accessibility & Inclusion

Debe usarse bien en teléfono con una mano y con teclado en escritorio; texto legible y contraste suficiente en claro y oscuro.
