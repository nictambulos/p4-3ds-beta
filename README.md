# Persona 4 · PS2 → Nintendo 3DS

**Port no oficial en beta, desarrollado con ayuda de IA.** Una aventura de
Inaba adaptada a las dos pantallas de la 3DS. Explora el mapa, consulta la
enciclopedia de Personas desde la pantalla inferior.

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

**Un solo programa:** [Windows](P4Instalar.exe) · [Linux](p4instalar)

1. Elige tu ISO de *Persona 4* de PS2 estadounidense (SLUS-21782).
2. Elige la tarjeta SD de la 3DS (unos 7 GB libres).
3. Elige **Español** o **English** y pulsa *Preparar la SD*.

En Linux: `./p4instalar juego.iso /ruta/de/la/SD es` (o `en`).

El instalador saca todo de **tu** ISO y lo deja en `3ds/Persona4Port`:

- los datos del juego;
- las 21 cinemáticas, convertidas al formato de la 3DS;
- la Wiki con los 201 Personas girando en 3D en la pantalla de abajo;
- el port y la pantalla de abajo en el idioma elegido.

Si se corta, vuelve a abrirlo: aprovecha lo que ya estaba hecho. Para cambiar
de idioma, repítelo con el otro. No toca tus partidas y guarda una copia
`.bak` del programa anterior.

- **Sonido y cinemáticas:** ejecuta DSP1 una vez en la consola. Sin
  `dspfirm.cdc` la cinemática de apertura puede quedarse parada.
- **Diálogos en español:** los menús del port, la pantalla de abajo y la Wiki
  salen en español, pero el guion traducido (`e2.bin`) no se distribuye aquí.
  Si lo tienes, ponlo junto al instalador y lo copia. Sin él, los diálogos
  salen en inglés.
- La pestaña de saltos se ha quitado.

**English:** run the installer, pick your US ISO, your SD card and *English*.
Videos, the 3D Persona wiki and the bottom screen are generated from your ISO.

Otros archivos: [acceso directo HOME](P4.cia) · [Android](P4SD.apk) (solo
prepara los datos, sin cinemáticas ni Wiki) · [versiones anteriores y
preparador antiguo](preparador/english/README.md). El código del instalador está
en `preparador/unificado/`. La ISO y los CVM no se distribuyen aquí.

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
- Mapa, estado y Wiki de Personas en la pantalla inferior.
- Cámara de mazmorra ajustada, movimiento con la palanca y efectos de cofres.
- Preparación local y envío FTP/FTPS desde el [builder Python](preparador/english/README.md).
- Código de parches en `parches/`, módulos en `modulos/`, preparadores en
  `preparador/` y herramientas de prueba en `herramientas/`.

## Estado y límites

Las pruebas del preparador incluyen archivos corruptos del mismo tamaño,
paquetes inválidos y restauración. La beta puede colgarse en escenas cargadas.
Pesca, avisos de combate y algunos efectos gráficos siguen pendientes de
pruebas. La revisión inglesa 3 corrige etiquetas y biografías y reduce redibujados del mapa inferior. Falta validar una partida completa y medir el rendimiento en una Old 3DS real. Los vídeos se convierten desde tu ISO. No se garantiza una partida completa sin fallos.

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
