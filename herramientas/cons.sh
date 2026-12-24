#!/bin/bash
# cons.sh NOMBRE args... : construye en la carpeta del emulador
cd "$(dirname "$(readlink -f "$0")")/../.."; python3 trabajo/work/fix.py emu/home/azahar-emu/sdmc/3ds/Persona4Port/$1.3dsx "${@:2}" 2>&1 | tail -1 | cut -c1-160
