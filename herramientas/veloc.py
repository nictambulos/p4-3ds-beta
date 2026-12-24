# veloc.py ID PANT : velocidad del protagonista (piso 28, pasillo largo) con palanca a medias y entera
import sys,time,subprocess as sp,os,math
from monton import *
from pos import pos
from cofre import lista
I,P=sys.argv[1:3]; e=Emu(I); en=dict(os.environ,PANT=P); a0=pos(e); m0=e.u(lista(e,1)+0x164); fl=lambda v:struct.unpack('<I',struct.pack('<f',v))[0]
def mide(t):
    for i,v in enumerate(a0): e.w(m0+0x30+4*i,fl(v))
    time.sleep(.5); q=sp.Popen(['python3','mando.py',t],env=en,stdout=sp.DEVNULL,stderr=sp.DEVNULL); r=[]; a=pos(e); f=e.u(0x939048)
    while q.poll() is None:
        time.sleep(.08); b=pos(e); g=e.u(0x939048)
        if g>f: r.append(round(math.dist(a,b)/(g-f),1)); a=b; f=g
    return r
for t in ('arr:.5','mod+arr:.5','mod+arr+der:.5'): print(sys.argv[3:],t,mide(t),flush=True)
