# Instalador unificado

`./haz.sh` compila `P4Instalar.exe` y `p4instalar` (Zig 0.13, ruta en `ZIG`).

- `p4instalar.c`: ventana, copia de la ISO, idioma y programa.
- `video.c`: cinemáticas SFD (MPEG-1 + ADX) a P4M (ETC1, 32 kHz).
- `wiki.c`: modelos de los Personas a `wiki.bin`, 72 vistas por Persona.
- `datos.z`: programas y dibujos de los dos idiomas (`empaca.py`).
- `pestanas.py`: cabeceras de la pantalla de abajo, sin la pestaña de saltos.
- `guion.c`: crea el parche de los diálogos en español sobre DATA.CVM y BTL.CVM.
