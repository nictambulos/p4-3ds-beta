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

### Qué descargar / What to download

| Tu PC / Your PC | Descarga solo esto / Download only this |
|---|---|
| Windows | **[P4Instalar.exe](https://github.com/nictambulos/p4-3ds-beta/raw/main/P4Instalar.exe)** |
| Linux | **[p4instalar](https://github.com/nictambulos/p4-3ds-beta/raw/main/p4instalar)** |

**Español:** es un solo programa, para instalar y para actualizar. Todo lo demás
del repositorio y las versiones antiguas de Releases no te hacen falta.

**English:** one program, both to install and to update. You don't need any other
file in this repo, nor the older Releases. Steps in English:
[jump to English](#english).

### Instalar por primera vez

1. Elige tu ISO de *Persona 4* de PS2 estadounidense (SLUS-21782).
2. Elige la tarjeta SD de la 3DS (unos 7 GB libres).
3. Elige **Español** o **English** y pulsa *Instalar o actualizar*.

En Linux, dale permiso con `chmod +x p4instalar` y ábrelo, o usa:
`./p4instalar juego.iso /ruta/de/la/SD es` (o `en`).

El instalador saca todo de **tu** ISO y lo deja en `3ds/Persona4Port`:

- los datos del juego;
- las 21 cinemáticas, convertidas al formato de la 3DS;
- la Wiki con los 201 Personas girando en 3D en la pantalla de abajo;
- el port y la pantalla de abajo en el idioma elegido.

**Novedades experimentales (New 3DS):** el juego pide la velocidad alta de la
consola y, al subir el control 3D, muestra las escenas en 3D estereoscópico
(solo con el suavizado activado). Comprobado en emulador; falta medirlo en una
consola real.

Si se corta, vuelve a abrirlo: aprovecha lo que ya estaba hecho. Para cambiar
de idioma, repítelo con el otro. Guarda una copia `.bak` del programa anterior.

### ⚠️ Falta un paso: instalar el icono con FBI

El juego **no aparece solo en el menú HOME**. La primera vez hay que instalar
su icono, `P4.cia`. **El instalador ya lo deja copiado en la SD:**

1. Expulsa la SD con seguridad.
2. Pon la SD en la 3DS y abre **FBI**.
3. Entra en **SD**, elige **P4.cia** y pulsa **Install CIA**.
4. Vuelve al menú HOME y abre **Persona 4 (beta)**.

Si no lo ves en la SD, descarga [P4.cia](https://github.com/nictambulos/p4-3ds-beta/raw/main/P4.cia) y cópialo tú, o en FBI usa **Remote Install → Scan QR Code** con
[este QR](docs/qr_instalar.png) (la consola necesita wifi).

`P4.cia` es solo el icono: el juego lo pone el instalador, así que hacen falta
los dos. Necesitas una 3DS con Luma3DS y el Homebrew Launcher. Al actualizar el
juego no hace falta repetir este paso.

- **¿El icono se cierra nada más abrirlo?** El icono necesita que el *Homebrew
  Launcher* esté **instalado en el menú HOME**; abrirlo desde Rosalina o
  Descarga no basta. Instala con FBI
  [Homebrew_Launcher.cia](https://github.com/PabloMK7/homebrew_launcher_dummy/releases/latest).
  Mientras tanto, abre el juego desde el Homebrew Launcher.
- **¿Ya tienes el icono en el menú HOME?** No hace falta instalar `P4.cia` otra
  vez.
- **¿Ya habías descargado el instalador?** La versión actual es la **Beta 2.5**.
  Si no estás seguro de cuál tienes, descárgalo otra vez y actualiza.
- **Nuevo en la Beta 2.5:** la Old 2DS ahora sí se detecta y la imagen sale
  completa (antes se veía estirada y cortada). Probado en emulador; falta
  confirmarlo en consola.
- **Nuevo en la Beta 2.4:** el juego ya no se cierra solo si pasas más de 10
  segundos en el menú HOME, y avisa bien a la consola al salir (antes podía
  quedarse congelada). Probado en emulador; falta confirmarlo en consola.
- **Nuevo en la Beta 2.3:** al guardar, el juego ya no se queda congelado mientras
  escribe en la SD y muestra el aviso "Guardando". Cuando la consola va muy
  cargada (por ejemplo, en la niebla), baja un poco la resolución para ir más
  fluido. Falta confirmarlo en consola.
- **Nuevo en la Beta 2.2:** en las mazmorras la cámara se mueve con **L y R** (y
  con la palanca C en New 3DS), el avance automático espera a que termine la voz
  antes de pasar al texto siguiente, y los menús enseñan los botones de la 3DS
  (A, B, X, Y, L, R) en lugar de los de PS2.
- **Importante si jugaste una versión anterior:** el 14 de abril, al entrar por
  primera vez en la tele, el juego se saltaba el resto de la escena y te dejaba
  en casa. Está arreglado desde la Beta 2.1. Si te pasó, actualiza y carga una
  partida **anterior** a entrar en la tele para ver lo que te perdiste.

### Actualizar sin perder partidas

¿Ya lo tienes instalado? Descarga el instalador nuevo, elige **solo la SD** y el
idioma, y pulsa el botón: no hace falta la ISO. En Linux:
`./p4instalar /ruta/de/la/SD es`.

Antes de cambiar nada copia tus partidas y ajustes en
`3ds/Persona4Port/partidas_copia/` y comprueba la copia; si no puede, no
actualiza. Si la carpeta `save` está vacía y hay una copia, la devuelve. No
borres `3ds/Persona4Port/save`: ahí están tus partidas.

> **IMPORTANTE:** si actualizas el repositorio para actualizar el juego,
> **descarga y ejecuta también otra vez el instalador nuevo**. El juego va
> dentro del instalador: un instalador viejo pone el juego viejo.

- **Sonido y cinemáticas:** ejecuta DSP1 una vez en la consola. Sin
  `dspfirm.cdc` la cinemática de apertura puede quedarse parada.
- **Diálogos en español:** si eliges *Español*, el instalador también traduce
  los diálogos sobre los textos de tu ISO. Traducción hecha con IA: puede tener
  errores.
- **Pestaña SALTOS:** en la pantalla de abajo puedes ir directo a peleas, mapas,
  escenas, mazmorras, lugares y videos. **Saltar cambia la historia:** puedes
  perderte partes del juego y no hay forma de volver, salvo cargar una partida
  anterior. Guarda antes en otra ranura. Ahora el juego avisa y pide un segundo
  toque.
- **Old 2DS:** la pantalla salía estirada y cortada. En esta versión se dibuja
  completa; probado solo en emulador, falta confirmarlo en la consola.

- **Pelea nueva:** A ataca, B defiende, X Persona, Y objetos, R cambia de
  Persona, L analiza, SELECT huye, START ataca en automático e izquierda abre
  las tácticas. En la lista de habilidades, L y R cambian de Persona.

## English

1. Download the installer: [Windows](https://github.com/nictambulos/p4-3ds-beta/raw/main/P4Instalar.exe) or [Linux](https://github.com/nictambulos/p4-3ds-beta/raw/main/p4instalar)
   (on Linux, run `chmod +x p4instalar` first).
2. **First time:** pick your own US PS2 ISO (SLUS-21782), your SD card (about
   7 GB free) and *English*.
3. **Updating:** pick only your SD card and *English*.

Videos, the 3D Persona wiki and the bottom screen are generated from your ISO.
To update, download the new installer and pick only the SD card: no ISO needed,
and your saves are backed up first.

**⚠️ One more step: install the icon with FBI (first time only).** The
installer already copies [P4.cia](https://github.com/nictambulos/p4-3ds-beta/raw/main/P4.cia) to the SD card. Open **FBI** on the 3DS, go to **SD →
P4.cia → Install CIA**, then open **Persona 4 (beta)** from the HOME Menu. Or
scan [this QR](docs/qr_instalar.png) with FBI's Remote Install. The CIA is only
the icon: you still need to run the installer.

**Does the icon close right after opening it?** It needs the *Homebrew Launcher*
**installed on the HOME Menu**; opening it through Rosalina or Download Play is
not enough. Install
[Homebrew_Launcher.cia](https://github.com/PabloMK7/homebrew_launcher_dummy/releases/latest)
with FBI. Meanwhile, start the game from the Homebrew Launcher.

Already have the icon on the HOME Menu? No need to install `P4.cia` again. Used
an earlier installer? The current version is **Beta 2.5**. If you are not sure
which one you have, download it again and update.

**New in Beta 2.5:** the Old 2DS is now detected correctly, so the whole picture
shows (it was stretched and cut off before). Tested in an emulator; not
confirmed on a real console yet.

**New in Beta 2.4:** the game no longer closes itself after about 10 seconds in
the HOME Menu, and it now tells the console properly when it exits (it could
freeze before). Tested in an emulator; not confirmed on a real console yet.

**New in Beta 2.3:** saving no longer freezes the picture while the SD card is
being written, and the "Saving" message now shows. When the GPU is overloaded
(for example in the fog), the game lowers the resolution to run smoother. Not
confirmed on a real console yet.

**New in Beta 2.2:** in dungeons, turn the camera with **L and R** (or the
C-Stick on New 3DS); auto-advance now waits for the voice line to end before
moving on; and menus show 3DS buttons (A, B, X, Y, L, R) instead of PS2 ones.

**Important if you played an older version:** on April 14, the first time you
enter the TV, the game skipped the rest of the scene and left you at home. Fixed
since Beta 2.1. If it happened to you, update and load a save from **before**
entering the TV to see what you missed.

**New (1 Jan 2027):** the picture should now fit the screen on Old 2DS (tested
only in an emulator so far), New 3DS models get more video memory, and the
JUMPS tab warns you first: jumping changes the story and you can miss parts of
the game. Save in another slot before you jump.

New battle buttons: A attack, B guard, X Persona, Y items, R switch Persona,
L analysis, SELECT escape, START rush, left tactics.

> **IMPORTANT:** if you update the repo to update the game, **download and run
> the new installer again** too. The game is inside the installer: an old
> installer puts the old game on your SD.

Otros archivos: [acceso directo HOME](https://github.com/nictambulos/p4-3ds-beta/raw/main/P4.cia) · [Android](P4SD.apk) (solo
prepara los datos, sin cinemáticas ni Wiki) · [versiones anteriores y
preparador antiguo](preparador/english/README.md). El código del instalador está
en `preparador/unificado/`. La ISO y los CVM no se distribuyen aquí.

## La pantalla inferior

## Pelea nueva

Capturas del port en emulador, con la versión en español.

| Menú | Habilidades | Objetivo |
| --- | --- | --- |
| ![Menú de pelea](docs/pelea-menu.png) | ![Lista de habilidades](docs/pelea-habilidades.png) | ![Marca sobre el enemigo](docs/pelea-objetivo.png) |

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
La pesca solo se ha probado en emulador. Avisos de combate y algunos efectos gráficos siguen pendientes de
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
