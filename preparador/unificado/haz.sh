#!/bin/bash
# haz.sh : compila el instalador para Windows y Linux (ziglang 0.13; ruta en ZIG)
# datos.z lleva los programas ya parcheados y los dibujos de los dos idiomas (empaca.py). No lleva modelos ni videos del juego.
Z=${ZIG:-zig}; cd "$(dirname "$0")"
$Z cc -target x86_64-windows-gnu -O2 -s -w -municode -Wl,--subsystem,windows p4instalar.c -o P4Instalar.exe -lcomdlg32 -lshell32 -lole32 -lcomctl32 -lgdi32 -luser32
$Z cc -target x86_64-linux-musl -static -O2 -s -w p4instalar.c -o p4instalar
