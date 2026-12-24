# descarta.py ID PANT PELEA salida : pelea y baraja hasta la pantalla de descartar; abre la ficha y la fotografia
import sys,time,subprocess as sp,os,random
from monton import *
I,P,v,out=sys.argv[1:5]; en=dict(os.environ,PANT=P,COL='3'); e=Emu(I); t0=time.time()
tec=lambda *a: sp.run(['python3','mando.py',*a],env=en)
def panel():
    for h in(0x764adc,0x764ae8,0x764af4):
        p=e.u(h);k=0
        while p and k<200:
            d=e.b(p,0x54)
            if d.startswith(b'battle_shuffle_panel\0'): return struct.unpack_from('<I',d,0x38)[0]
            p=struct.unpack_from('<I',d,0x3c)[0]; k+=1
while time.time()-t0<100:
    if sp.run(['python3','bara.py',I,P,'40',v],capture_output=True,text=True).stdout[:4]!='BARA': break
    sp.run(['python3','llena.py',I]); time.sleep(3); tec('a:.1'); time.sleep(1+random.random()*2)
    while time.time()-t0<110:
        q=panel()
        if not q: break
        if e.u(q+0x4c)&4:
            time.sleep(1); sp.run(['python3','foto.py',P,out,'foto','y','espera:2.5','foto','b','espera:2','foto'],env=en,capture_output=True); print('FICHA'); sys.exit()
        tec('a:.1'); time.sleep(1.3)
    time.sleep(4)
print('nada')
