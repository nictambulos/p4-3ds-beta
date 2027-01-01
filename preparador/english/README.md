# Preparador y cambio de idioma

> ⚠️ **Herramienta antigua.** Para jugar o actualizar usa solo el
> [instalador nuevo](../../README.md#empieza-aquí). / **Old tool.** To play or
> update, use only the [new installer](../../README.md#english).

El preparador extrae los cuatro CVM de tu propia ISO estadounidense
(SLUS-21782). El gestor de idiomas instala los archivos de cada versión
juntos y conserva una copia de lo que reemplaza. No modifica partidas.

## Preparar la SD

En Windows abre `P4Preparar.exe`. Pulsa **English** para cambiar la interfaz
y los mensajes a inglés, o **Español** para volver. Elige la ISO, la raíz de
la SD o su carpeta `3ds`, y el 3DSX compatible si lo tienes. En Linux:

```sh
chmod +x p4preparar
P4_LANGUAGE=en ./p4preparar juego.iso /ruta/SD Persona4Port.3dsx
```

Los CVM existentes se comparan con la ISO antes de omitir la copia. Una
copia dañada del mismo tamaño se vuelve a extraer. La comprobación puede
tardar varios minutos. El programa reconoce el 3DSX español beta 18 y el
inglés revisión 3. Elegir solo el 3DSX no instala los archivos del idioma.

## Cambiar el idioma completo en una SD preparada

Descarga y extrae el [paquete inglés revisión 3](https://github.com/nictambulos/p4-3ds-beta/releases/tag/english-preview-2)
o conserva una copia completa de los archivos españoles. Requiere Python 3.8 o posterior.

```sh
python3 preparador/english/p4_language.py install --language en --pack Persona4Port-English-3.zip --sd /ruta/SD
python3 preparador/english/p4_language.py install --language es --pack /ruta/paquete-es --sd /ruta/SD
python3 preparador/english/p4_language.py restore --sd /ruta/SD
```

El paquete español debe contener `Persona4Port.3dsx`, `abajo.bin`,
`wiki.bin`, `tele.bin` y `e2.bin`. Si falta el 3DSX español en una carpeta,
se usa el del repositorio. Los demás archivos debes aportarlos tú.
El paquete inglés se verifica con SHA-256. Para el español se verifica el
3DSX y la cabecera de los recursos disponibles. No se garantiza que recursos
de otra revisión sean compatibles. No mezcles revisiones.

Se acepta una carpeta o ZIP con los archivos en su raíz, en `Persona4Port/`
o en `3ds/Persona4Port/`. El gestor guarda una copia en
`3ds/Persona4Port/.p4-language-backups/`. `restore` recupera la última
copia pendiente. Usa `--backup RUTA` para elegir otra. Si un archivo cambió
después de instalar, la restauración se detiene. `--force` permite continuar
tras revisar esos cambios. Conserva espacio libre para los recursos y sus
copias. Ante un corte de corriente, ejecuta `restore` para recuperar una
transacción preparada.

## Preparar y enviar por FTP

```sh
python3 preparador/english/p4_builder.py juego.iso --output /ruta/SD --language en --pack Persona4Port-English-3.zip
python3 preparador/english/p4_builder.py juego.iso --ftps 192.168.1.50 --port 5000 --user anonymous --language en --pack Persona4Port-English-3.zip
```

También acepta `--ftp` para una red local de confianza. FTP sin TLS transmite
credenciales y datos sin cifrar. `--overwrite` autoriza reemplazar archivos
remotos; se conservan copias con sufijo `.p4-backup-`. El servidor debe permitir
lectura y renombrado. Los archivos de idioma se verifican por SHA-256 antes
de activarse. El envío necesita espacio temporal adicional. `--send-3dsx-only`
no se combina con un cambio de idioma completo.

## English summary

Use `p4_language.py install --language en|es --pack PACK --sd SD` to switch a
prepared SD. Use `restore --sd SD` to undo the last switch. The pack must be
complete. The Windows native UI can switch languages with its language button.
The Python builder can also prepare the ISO and install a pack in one step.
Android accepts the supported 3DSX but does not yet install language packs;
copy the complete matching pack to the SD manually after backing up saves.

## Tests

```sh
python3 -m unittest discover -s preparador/english/tests -v
```

The tests cover invalid packs, backup integrity, rollback, restoration and
preservation of unrelated files. Native preparation compares CVMs byte by
byte. Hardware and full-game testing are still needed.


## Rendimiento y compilación

La revisión 3 conserva una copia de los datos que afectan al mapa inferior y
omite su redibujado cuando permanecen iguales. El registro periódico de
rendimiento queda desactivado salvo que se defina PERF_LOG. La Wiki y otros
sistemas todavía pueden producir pausas de lectura. No hay mediciones en una
Old 3DS real que permitan garantizar una tasa de cuadros constante.

El gestor acepta los paquetes completos de las revisiones 2 y 3 y rechaza
mezclas. Prepara primero la SD con el 3DSX español compatible y después instala
el paquete inglés completo.

Para reconstruir el 3DSX se necesitan Python 3, keystone-engine, Zig 0.13 y
el 3DSX base compatible usado por el parcheador. El SHA-256 de la base usada
para esta revisión es a6fd70aaafb5e8bb05ae3276de3830bf3287a36ec851d6e8055094f4c0d5524e.
El archivo base no es el 3DSX español ya parcheado.

    python3 preparador/english/make_english.py --project . --base BASE.3dsx --zig RUTA_ZIG --output English.3dsx

Los scripts de `localizacion/` reconstruyen la Wiki y los rótulos de saltos a
partir de tus recursos originales. Requieren Pillow y las fuentes Ubuntu Sans.
