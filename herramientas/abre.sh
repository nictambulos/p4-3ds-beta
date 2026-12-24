#!/bin/bash
# abre.sh ID PANT BUILD CAT VAL : abre y salta; espera hasta estar listo
S=/ruta/al/proyecto; [ -n "$1" ] || exit; ./para.sh $1 2>/dev/null; timeout 60 ./pru.sh $3 $1 $2 >/dev/null 2>&1; python3 -c "
from monton import *
import time
for i in range(20):
    try: e=Emu('$1'); e.salta($4,$5); break
    except AssertionError: time.sleep(1)"; sleep 7
