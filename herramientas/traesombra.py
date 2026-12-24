# traesombra.py ID PANT PISO SALIDA DX DZ [k] : pone la sombra k a (DX,DZ) del protagonista y saca 6 fotos seguidas
import sys,time,subprocess as sp,os,math
from monton import *
from pos import pos
I,P,V,O,DX,DZ=sys.argv[1:7]; K=int(sys.argv[7]) if len(sys.argv)>7 else 0; S='/ruta/al/proyecto/'; e=Emu(I); en=dict(os.environ,PANT=P,COL='3',SUF=I); fl=lambda v:struct.unpack('<I',struct.pack('<f',v))[0]
if V!='-': e.salta(3,int(V)); time.sleep(6)
L=[0x7e8c00+0x750*k for k in range(15) if e.u(0x7e8c00+0x750*k+0x48)]; b=L[K]; p=pos(e); c=e.u(e.u(0x764b70)+4); M=struct.unpack('<16f',e.b(c+0x50,64)); h=math.hypot(M[8],M[10]); fx,fz=M[8]/h,M[10]/h; X,Z=p[0]+fx*float(DX)+fz*float(DZ),p[2]+fz*float(DX)-fx*float(DZ)
x=struct.unpack('<f',e.b(b+0x19c,4))[0]; mm=[(i,q) for i in range(0,0x750,4) for q in[e.u(b+i)] if 0x8000000<q<0xc000000 and abs(struct.unpack('<f',e.b(q+0x30,4))[0]-x)<5]
print('sombra',hex(b),'modelos',[(hex(i),hex(q)) for i,q in mm],'jug',p)
for i in(0x19c,): e.w(b+i,fl(X)); e.w(b+i+8,fl(Z))
for i,q in mm: e.w(q+0x30,fl(X)); e.w(q+0x34,fl(p[1])); e.w(q+0x38,fl(Z))
sp.run(['python3','foto.py',P,S+O+'.png']+'espera:.25 foto espera:.25 foto espera:.3 foto espera:.3 foto espera:.3 foto espera:.3 foto'.split(),env=en,stdout=sp.DEVNULL)
os.system(f'cp {S}{O}.png {S}{O}_s.png') if 0 else None; print('fin',pos(e),[round(struct.unpack('<f',e.b(b+0x19c+o,4))[0]) for o in(0,4,8)])
