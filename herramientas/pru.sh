#!/bin/bash
# pru.sh BUILD ID PANT : arranca con copia de la partida, la carga y deja el emulador abierto
S=/ruta/al/proyecto; cd $S/work; ./para.sh $2; export PANT=$3 SUF=$2
SAVE=${SAVE:-$(realpath ../..)/consola12/save} CLK=${CLK:-100} JUMP="${EST-400:8:1:0}" ./lanza_v.sh $1 $2 ""; L=$S/h_$2/azahar-emu/sdmc/p4_3ds.log
for i in $(seq 60); do grep -q "frame 480" $L 2>/dev/null && break; sleep .5; done
[ -n "$TITULO" ] && exit
python3 mando.py a espera:1.2 a espera:1.2; for i in 1 2 3 4 5 6 7 8 9 10 11 12 13; do grep -q "F007_002.P01" $L && break; python3 mando.py a espera:1; done; python3 mando.py espera:2.5
