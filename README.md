# Persona 4 (PS2) → Nintendo 3DS · BETA

**English Preview 2 (experimental)** — [Download the English build and source](https://github.com/nictambulos/p4-3ds-beta/releases/tag/english-preview-2). Includes English Wiki and Jumps captions. Back up saves before installing. Translations still need proofreading and full playtesting.


![logo](docs/logo.svg)

**Port no oficial hecho con IA.** El trabajo técnico (parches, código C, herramientas, traducción de la interfaz y pruebas) lo hizo
**Claude**, la IA de Anthropic, con Claude Code. La dirección, las ideas y las pruebas en una 3DS real son de quien publica este repo.

> ⚠️ **Es una beta.** Puede colgarse. Guarda seguido y haz copia de tu partida.

## Novedades de la versión 18 (beta)
- **Arranque:** bandera de Colombia y «Hecho con Claude».
- **Sombras de las mazmorras:** el cuerpo ya sale cerrado y redondo y los brazos no se recortan.
- **Destellos de combate y luces:** corregido el cálculo de su posición.
- **Programas nuevos:** preparan la SD a partir de tu ISO, en Windows, Linux o Android.

Si ya preparaste la SD antes, vuelve a pasar el preparador con el `.3dsx` incluido para tener la versión 18. Tus partidas no se tocan.

Probada en el emulador Azahar (combates, saltos entre pisos, calendario, diálogos) sin caídas. **En una 3DS real la versión 18 aún no se ha probado a fondo.**

## Archivos incluidos y requisitos

El repositorio incluye `Persona4Port.3dsx` (beta 18) y `P4.cia` (icono de acceso directo al menú HOME). El ejecutable contiene código del juego original. El CIA solo instala el icono y requiere el 3DSX en la SD.

Este proyecto no distribuye la ISO, los archivos CVM, música, imágenes ni guion del juego. Necesitas tu propia copia de Persona 4 de PS2, versión estadounidense (SLUS-21782). Persona 4 pertenece a ATLUS / SEGA y este proyecto no está afiliado ni aprobado por ellas.

Descarga [Persona4Port.3dsx](https://raw.githubusercontent.com/nictambulos/p4-3ds-beta/main/Persona4Port.3dsx) y selecciónalo en el preparador al elegir tu ISO y la SD. Consulta [Cómo poner los archivos de tu ISO](#cómo-poner-los-archivos-de-tu-iso).

## Qué hay
| Carpeta | Contenido |
|---|---|
| `Persona4Port.3dsx` | Ejecutable del port, beta 18 |
| `parches/` | `fix.py`: todos los cambios sobre el ejecutable base, cada uno con su motivo |
| `modulos/` | Código C añadido: pantalla de abajo, wiki, niebla, sombras, partículas, cámara, palanca |
| `P4Preparar.exe`, `P4SD.apk`, `p4preparar` | Preparan la SD con tu ISO en Windows, Android y Linux |
| `preparador/` | El código de esos programas |
| `P4.cia` | El icono del menú HOME, listo para instalar |
| `lanzador/` | El icono para el menú HOME y el guion que lo genera |
| `herramientas/` | Pruebas automáticas en el emulador Azahar: recorrer pisos, forzar combates, fotos, depurador |

## English builder and FTP

The [English builder](preparador/english/README.md) prepares your own US ISO to a local folder or transfers the prepared files to your 3DS over FTP. It requires Python 3 and the included native preparer. Native error diagnostics may still be in Spanish.

```sh
python3 preparador/english/p4_builder.py /path/to/game.iso --ftp 192.168.1.50 --port 5000 --user anonymous
```

Use only a trusted local network for plain FTP. See the English guide for FTPS, local output and the 3DSX-only option.

## Cómo poner los archivos de tu ISO
La 3DS **no lee la ISO**. Estos programas sacan de ella lo que hace falta, lo comprueban y lo dejan en su carpeta de la SD:

| Tengo… | Descarga |
|---|---|
| PC con Windows | [**P4Preparar.exe**](https://raw.githubusercontent.com/nictambulos/p4-3ds-beta/main/P4Preparar.exe) |
| Solo un móvil Android (5.0 o más) | [**P4SD.apk**](https://raw.githubusercontent.com/nictambulos/p4-3ds-beta/main/P4SD.apk) |
| PC con Linux | [p4preparar](https://raw.githubusercontent.com/nictambulos/p4-3ds-beta/main/p4preparar) (por terminal: `./p4preparar juego.iso /ruta/de/la/SD`) |

**Necesitas**
- Tu propia copia de *Persona 4* de PS2, **versión americana (SLUS-21782)**, en un archivo `.iso`. Aquí no se da ni se enlaza.
- Una 3DS con Luma3DS y el Homebrew Launcher, y unos **4 GB libres** en la SD.
- El programa del port, [`Persona4Port.3dsx`](https://raw.githubusercontent.com/nictambulos/p4-3ds-beta/main/Persona4Port.3dsx), incluido en este repositorio. También puedes usar una copia base compatible para que el preparador aplique los parches.

### En Windows
1. Mete la SD de la 3DS en el PC y abre `P4Preparar.exe`. Windows puede avisar de que no conoce el programa, porque no está firmado; el código está en `preparador/pc`.
2. Elige tu ISO, luego la SD y, si lo tienes, tu `Persona4Port.3dsx`.
3. Pulsa **Preparar la SD** y espera al mensaje final. Puede tardar bastante, según la SD.

### En Android, sin PC
1. Pon la SD en el móvil: en su ranura o con un **lector de tarjetas USB** (adaptador OTG).
2. Descarga `P4SD.apk`, ábrelo y permite instalar apps de esa fuente. El código está en `preparador/android`.
3. Elige tu ISO, que tiene que estar guardada en el móvil, y luego la SD. En el selector entra en la **tarjeta** y pulsa **Usar esta carpeta** (o **Seleccionar**, según tu Android). Si no te deja elegir la tarjeta entera, elige la carpeta `3ds`.
4. Si lo tienes, elige tu `Persona4Port.3dsx`.
5. Pulsa **Preparar la SD** y deja la app abierta hasta el final. Luego expulsa la SD desde los ajustes del móvil.

La app está probada en un Android 7.1 virtual con una memoria USB como SD; **en móviles reales todavía no**. El programa de Windows está probado con Wine.

### A mano
1. En el PC, abre la ISO con [7-Zip](https://www.7-zip.org/) (clic derecho → *Abrir archivo*) o móntala con doble clic.
2. Busca estos cuatro archivos y cópialos **enteros, sin abrirlos ni descomprimirlos**:

   | Archivo | Tamaño aproximado |
   |---|---|
   | `DATA.CVM` | 3,0 GB |
   | `BTL.CVM` | 322 MB |
   | `BGM.CVM` | 248 MB |
   | `ENV.CVM` | 26 MB |

3. En la SD de la 3DS crea la carpeta `3ds/Persona4Port` y pégalos ahí, junto al programa. Tiene que quedar así:

   ```
   SD:/
   └── 3ds/
       └── Persona4Port/
           ├── Persona4Port.3dsx   ← el programa incluido
           ├── DATA.CVM            ← de tu ISO
           ├── BTL.CVM             ← de tu ISO
           ├── BGM.CVM             ← de tu ISO
           └── ENV.CVM             ← de tu ISO
   ```

4. Expulsa la SD con seguridad, ponla en la consola y abre **Persona4Port** desde el Homebrew Launcher, o desde el icono del QR de más abajo.

**Para tener sonido**, ejecuta una vez **DSP1** en la 3DS (crea `3ds/dspfirm.cdc`).

**Qué funciona solo con eso:** en el emulador Azahar arranca y llega al menú de cargar partida, **en inglés** y con la pantalla de abajo sin adornos.
El español, la wiki y la pantalla de abajo nueva usan archivos aparte (`e2.bin`, `abajo.bin`, `wiki.bin`, `tele.bin`) que no se publican porque llevan guion o imágenes del juego.
Los vídeos tampoco salen directos de la ISO: el port los usa convertidos (`movies/*.P4M`) y ese conversor no está aquí. Jugar sin ellos no está probado a fondo.

**Si no arranca**
- Mira que los nombres sean exactos y que no se llamen `DATA.CVM.CVM` ni estén dentro de otra carpeta.
- Si `DATA.CVM` mide mucho menos de 3 GB, la copia se cortó: cópialo otra vez.

## Instalar el icono con el QR
**Este QR no instala el juego.** Pone el logo en el menú HOME de la 3DS (que lo hace girar) y ese icono abre
`sdmc:/3ds/Persona4Port/Persona4Port.3dsx`. **Si no tienes ya ese archivo en tu SD, el icono no podrá abrir nada.**

Necesitas una 3DS con Luma3DS, FBI y el Homebrew Launcher instalado, y conexión wifi. Luego:

1. Abre **FBI** → **Remote Install** → **Scan QR Code**.
2. Apunta a este código y acepta la instalación:

![QR para instalar el icono](docs/qr_instalar.png)

**Si no lo lee**, en FBI entra en **Remote Install** → **Manually enter URL(s)** y escribe:
`https://raw.githubusercontent.com/nictambulos/p4-3ds-beta/main/P4.cia`
También puedes bajar [`P4.cia`](https://raw.githubusercontent.com/nictambulos/p4-3ds-beta/main/P4.cia) en el PC, copiarlo a la SD e instalarlo desde FBI → **SD**.

La cámara del móvil solo descarga el archivo: hay que escanearlo **desde FBI**. La instalación está probada en el emulador Azahar; **en una consola todavía no**.

Sale de la plantilla de [RetroArchForwarder3DS](https://github.com/Fadgiras/RetroArchForwarder3DS) (licencia MIT, incluida). El logo es un dibujo propio.

## Compartir esta página
Este otro QR es para el móvil y solo abre el repo. **No lo escanees con FBI.**

![QR de la página](docs/qr_repo.png)

## Qué añade el port
- Pantalla ampliada a los bordes de la 3DS, con menús y retratos recolocados.
- Pantalla de abajo útil: mapa, estado y una wiki de Personas en 3D que se completa al jugar.
- Interfaz en español.
- Mazmorras: cámara que no se pega al personaje, palanca que corre al inclinarla y efectos de cofres sin recuadro negro.
- Pregunta «¿Quieres quedártela?» antes de aceptar una carta de Persona.

## Fallos conocidos
- Sin probar a fondo: pesca y algunos avisos de combate.
- En la 3DS original los fotogramas bajan en escenas cargadas.
- Quedan efectos gráficos secundarios con el mismo error de posición que tenían las sombras, aún sin corregir.

## Cómo se construye
Hace falta Python 3 con `capstone`, `keystone-engine` y `ziglang` 0.13, y tu propio ejecutable base. Las rutas `/ruta/al/proyecto` de los guiones hay que cambiarlas por las tuyas.

```
python3 parches/fix.py salida.3dsx hd es
```

---
*English: unofficial, AI-made (Claude, by Anthropic) beta port of Persona 4 (PS2) to the Nintendo 3DS. Includes the beta 18 .3dsx, the HOME menu icon .cia, patches and tools. The game ISO and assets are not included. Not affiliated with ATLUS or SEGA.*
