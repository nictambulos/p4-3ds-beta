# Compilar y probar

## Requisitos

Para reconstruir el 3DSX se usan Python 3, `keystone-engine` y Zig 0.13.
También necesitas el 3DSX base compatible con el parcheador. El SHA-256 de la
base usada para la revisión inglesa 3 es
`a6fd70aaafb5e8bb05ae3276de3830bf3287a36ec851d6e8055094f4c0d5524e`.
La base anterior al parcheo no se incluye en el repositorio. La versión española
publicada en la raíz ya está parcheada y no sirve como base para este proceso.

```sh
python3 -m venv .venv
. .venv/bin/activate
python3 -m pip install keystone-engine Pillow
python3 preparador/english/make_english.py --project . --base /ruta/BASE.3dsx --zig /ruta/zig --output /ruta/English.3dsx
python3 -m unittest discover -s preparador/english/tests -v
```

Para la versión española, consulta el script `preparador/english/make_spanish.py`.

```sh
python3 preparador/english/make_spanish.py --project . --base /ruta/BASE.3dsx --zig /ruta/zig --output /ruta/Espanol.3dsx
```

La opción `--hd` habilita el ajuste de suavizado. Para probar la iluminación
atmosférica experimental, añade `--fog-style` al comando de la versión española.
Esta opción modifica la curva de niebla de la GPU PICA200. Conserva los colores
de niebla de la escena y no añade una pasada de pantalla completa. Está
desactivada por defecto y requiere comprobar el resultado en hardware real.

```sh
python3 preparador/english/make_spanish.py --project . --base /ruta/BASE.3dsx --zig /ruta/zig --output /ruta/Espanol-niebla.3dsx --fog-style
```

El efecto usa la unidad de niebla de la GPU. No incluye shaders de pantalla
completa ni sombras dinámicas nuevas. Los scripts generan el
ejecutable, no los recursos del juego ni los archivos auxiliares de pantalla.
Consulta [la guía del preparador](preparador/english/README.md) para los paquetes
de idioma. Usa tu propia copia del juego para las pruebas. Las pruebas en un
emulador no sustituyen las mediciones en una 3DS real.

## Organización

- `modulos/` contiene los módulos C que se incorporan al ejecutable.
- `parches/` contiene el parcheador y sus módulos auxiliares.
- `preparador/` contiene las herramientas de preparación y los idiomas.
- `lanzador/` contiene la plantilla y los scripts del acceso HOME.
- `herramientas/` contiene utilidades de depuración. Algunas requieren el
  entorno original de pruebas y pueden necesitar adaptar sus rutas locales.

## English

Install Python 3, keystone-engine and Zig 0.13. Use the commands above with
your compatible pre-patch base 3DSX. Run the unit tests and see
[CONTRIBUTING.md](CONTRIBUTING.md) before submitting a pull request.
