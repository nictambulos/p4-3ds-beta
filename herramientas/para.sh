#!/bin/bash
S=/ruta/al/proyecto
for s in TERM KILL; do for i in "$@"; do for p in $(pgrep -f AppRun.wrapped); do tr '\0' ' ' < /proc/$p/cmdline | grep -qF "$S/h_$i/" && kill -$s $p; done; done; sleep 1; done
