# Persona 4 · PS2 → Nintendo 3DS

**Port no oficial en beta, desarrollado con ayuda de IA.** Una aventura de
Inaba adaptada a las dos pantallas de la 3DS. Explora el mapa, consulta la
enciclopedia de Personas y recorre los saltos desde la pantalla inferior.

> Proyecto experimental. Guarda seguido y respalda tus partidas. No se ha
> completado una prueba de toda la partida en una 3DS real. Las traducciones
> inglesas todavía necesitan revisión.

![Logo del proyecto](docs/logo.png)

**Código abierto · MIT para el código original.** ¡Nos encantará que clones el
repo y sigas avanzando el port! Haz un fork, comparte tus mejoras o abre un
issue con tus pruebas. Consulta [Cómo colaborar](CONTRIBUTING.md),
[Compilación](BUILDING.md) y [Avisos de terceros](THIRD_PARTY_NOTICES.md).

[![Licencia MIT](https://img.shields.io/badge/c%C3%B3digo%20original-MIT-blue.svg)](LICENSE)


## Empieza aquí

- [English revisión 3 · paquete](https://github.com/nictambulos/p4-3ds-beta/releases/tag/english-revision-3) · [revisión 2](https://github.com/nictambulos/p4-3ds-beta/releases/tag/english-preview-2)
- [Preparador Windows](P4Preparar.exe) · [Linux](p4preparar) · [Android](P4SD.apk)
- [Guía del preparador y cambio español ↔ inglés](preparador/english/README.md)
- [3DSX español beta 18](Persona4Port.3dsx) · [Acceso directo HOME](P4.cia)

Necesitas tu propia ISO de *Persona 4* de PS2 estadounidense (SLUS-21782),
una 3DS preparada para homebrew y unos 4 GB libres. El preparador extrae
DATA, BTL, BGM y ENV desde tu ISO y comprueba la copia. La ISO y los CVM no
se distribuyen aquí. El CIA es un acceso directo y requiere el 3DSX en la SD.

## Preparar y cambiar de idioma

1. Abre el preparador y selecciona tu ISO y la raíz de la SD o su carpeta
   `3ds`. En Windows puedes cambiar el idioma de la interfaz.
2. Para inglés, descarga el ZIP de Preview 2. Para español, conserva los
   recursos de la revisión española correspondiente.
3. Usa el gestor de idiomas de la [guía](preparador/english/README.md) para
   instalar el paquete completo o restaurar el anterior. El gestor conserva
   copias de los archivos reemplazados y deja intactos los CVM y las partidas.

En Android puedes preparar los CVM con el selector de archivos. Para
cambiar el idioma completo, copia los archivos del paquete a
`3ds/Persona4Port` después de hacer una copia de seguridad.

> **Inglés: cinemáticas y Wiki / English: videos and Wiki.** El ZIP inglés no trae `wiki.bin` ni `tele.bin`. Si ya los tienes en `3ds/Persona4Port`, consérvalos. / Keep your existing `wiki.bin` and `tele.bin`; the English ZIP does not include them.

## La pantalla inferior

### Izanagi en la enciclopedia

![Fotograma renderizado de Izanagi en la Wiki](docs/izanagi-wiki-render.png)

Vista renderizada a partir de los fotogramas de la Wiki. El modelo usa
fotogramas de una animación 3D y puede girar en la pantalla inferior.

### Vistas del proyecto

Capturas archivadas de Azahar de una versión anterior. Algunas etiquetas
pueden aparecer en español.

| Mapa | Interior | Exterior |
|---|---|---|
| ![Mapa](docs/mapa-archivo.png) | ![Interior](docs/interior-archivo.png) | ![Exterior](docs/exterior-archivo.png) |

## Qué incluye

- Pantalla ampliada, menús y retratos recolocados.
- Mapa, estado, Wiki de Personas y saltos en la pantalla inferior.
- Cámara de mazmorra ajustada, movimiento con la palanca y efectos de cofres.
- Preparación local y envío FTP/FTPS desde el [builder Python](preparador/english/README.md).
- Código de parches en `parches/`, módulos en `modulos/`, preparadores en
  `preparador/` y herramientas de prueba en `herramientas/`.

## Estado y límites

Las pruebas del preparador incluyen archivos corruptos del mismo tamaño,
paquetes inválidos y restauración. La beta puede colgarse en escenas cargadas.
Pesca, avisos de combate y algunos efectos gráficos siguen pendientes de
pruebas. La revisión inglesa 3 corrige etiquetas y biografías y reduce redibujados del mapa inferior. Falta validar una partida completa y medir el rendimiento en una Old 3DS real. Los vídeos requieren recursos
convertidos que no se incluyen. No se garantiza una partida completa sin fallos.

## Sonido y acceso directo

Para sonido, ejecuta DSP1 una vez en la consola. Para instalar el acceso
directo, abre FBI → Remote Install → Scan QR Code. El QR instala solo el icono.

![QR del acceso directo](docs/qr_instalar.png)

![QR del repositorio](docs/qr_repo.png)

## Créditos

Persona 4 pertenece a ATLUS / SEGA. Proyecto no afiliado ni aprobado por
ellas. Trabajo original del port realizado con Claude y Claude Code.
El acceso directo parte de [RetroArchForwarder3DS](https://github.com/Fadgiras/RetroArchForwarder3DS)
(MIT). El logo del proyecto es un dibujo propio.
