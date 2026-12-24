# forza.py ID PANT [pelea] : pelea con el barajado forzado; 12 fotos -> dia/fz_ID.png
import sys,time,subprocess as sp,os
from monton import *
I,P=sys.argv[1:3]; v=int(sys.argv[3]) if len(sys.argv)>3 else 20; S='/ruta/al/proyecto/dia/'; e=Emu(I); en=dict(os.environ,PANT=P,SUF=I,COL='1')
if len(sys.argv)>4: e.w(0x939054,0)
if v>=0: e.salta(0,v); time.sleep(4); b=e.u(0x76449c); print(hex(b),e.b(b+0xcac,0x58).hex(' ',4)); sp.run(['python3','mando.py','x:.1'],env=en); t0=time.time(); ok=0
while time.time()-t0<32:
    b=e.u(0x76449c)
    if b and not ok:
        w=e.u(b+0xcac)
        pass
    if any(x[0]=='battle_shuffle' for x in tareas(e)): ok=1; break
    time.sleep(.03); k=globals().get('k',0)+1
    if k%60==0: sp.run(['python3','mando.py','a:.1'],env=en)
print('barajado',ok,round(time.time()-t0))
if ok:
    F=[]
    for j in range(12):
        o=f'{S}fz_{I}{j:02d}.png'; sp.run(['python3','foto.py',P,o,'foto'],env=en,stdout=sp.DEVNULL); F.append(o); time.sleep(.3)
        if j in(6,9): sp.run(['python3','mando.py','a:.1'],env=en)
    sp.run(['montage',*F,'-tile','6x','-geometry','+1+1',f'{S}fz_{I}.png'])
