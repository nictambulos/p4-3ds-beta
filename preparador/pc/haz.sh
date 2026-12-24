#!/bin/bash
# haz.sh : compila el programa para Windows y Linux (ziglang 0.13). Antes: haz_parche.py BASE FINAL parche.h
Z=${ZIG:-zig}
$Z cc -target x86_64-windows-gnu -O2 -s -municode -Wl,--subsystem,windows p4.c -o P4Preparar.exe -lcomdlg32 -lshell32 -lole32 -lcomctl32 -lgdi32 -luser32 &
$Z cc -target x86_64-linux-musl -static -O2 -s p4.c -o p4preparar & wait; ls -la P4Preparar.exe p4preparar
