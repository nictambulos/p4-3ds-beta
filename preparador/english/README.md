# Preparador y cambio de idioma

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
inglés Preview 2. Elegir solo el 3DSX no instala los archivos del idioma.

## Cambiar el idioma completo en una SD preparada

Descarga y extrae el [paquete inglés Preview 2](https://github.com/nictambulos/p4-3ds-beta/releases/tag/english-preview-2)
o conserva una copia completa de los archivos españoles. Requiere Python 3.8 o posterior.

```sh
python3 preparador/english/p4_language.py install --language en --pack Persona4Port-English-Preview2.zip --sd /ruta/SD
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
python3 preparador/english/p4_builder.py juego.iso --output /ruta/SD --language en --pack Persona4Port-English-Preview2.zip
python3 preparador/english/p4_builder.py juego.iso --ftps 192.168.1.50 --port 5000 --user anonymous --language en --pack Persona4Port-English-Preview2.zip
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
