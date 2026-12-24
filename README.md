# Persona 4 (PS2) → Nintendo 3DS · BETA

![logo](docs/logo.png)

**Port no oficial hecho con IA.** El trabajo técnico (parches, código C, herramientas, traducción de la interfaz y pruebas) lo hizo
**Claude**, la IA de Anthropic, con Claude Code. La dirección, las ideas y las pruebas en una 3DS real son de quien publica este repo.

> ⚠️ **Es una beta.** Puede colgarse. Guarda seguido y haz copia de tu partida.

## Qué NO hay aquí
Este repo **no incluye el juego** ni nada sacado de él: ni la ISO, ni `DATA.CVM`, ni el ejecutable convertido, ni música, imágenes o
guion (tampoco el guion traducido). *Persona 4* es de **ATLUS / SEGA**. Este proyecto no tiene relación con ellas ni está aprobado por ellas.

Por eso, **clonar este repo no basta para jugar**: los parches se aplican sobre un `.3dsx` base que no se distribuye.

## Qué hay
| Carpeta | Contenido |
|---|---|
| `parches/` | `fix.py`: todos los cambios sobre el ejecutable base, cada uno con su motivo |
| `modulos/` | Código C añadido: pantalla de abajo, wiki, niebla, sombras, partículas, cámara, palanca |
| `P4.cia` | El icono del menú HOME, listo para instalar |
| `lanzador/` | El icono para el menú HOME y el guion que lo genera |
| `herramientas/` | Pruebas automáticas en el emulador Azahar: recorrer pisos, forzar combates, fotos, depurador |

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
- Las sombras de las mazmorras aún se están arreglando.

## Cómo se construye
Hace falta Python 3 con `capstone`, `keystone-engine` y `ziglang` 0.13, y tu propio ejecutable base. Las rutas `/ruta/al/proyecto` de los guiones hay que cambiarlas por las tuyas.

```
python3 parches/fix.py salida.3dsx hd es
```

---
*English: unofficial, AI-made (Claude, by Anthropic) beta port of Persona 4 (PS2) to the Nintendo 3DS. Patches and tools only; no game files are included. Not affiliated with ATLUS or SEGA.*
