# vecofre.py ID k d off : teletransporta junto al cofre k y enciende todas las salas
import sys,math,time
from monton import *
from cofre import cofres,lista
e=Emu(sys.argv[1]); k=int(sys.argv[2]); d=float(sys.argv[3]); off=float(sys.argv[4]) if len(sys.argv)>4 else 0
fl=lambda v:struct.unpack('<I',struct.pack('<f',v))[0]
print('mascara',e.b(0x7d24b0,0x80).hex(' ',2)); print('celda',e.u(0x7642ec),e.u(0x7642e8))
a,x,y,z,g,_=cofres(e)[k]; t=math.radians(g+off); m=e.u(lista(e,1)+0x164)
for i,v in enumerate((x+d*math.sin(t),y,z+d*math.cos(t))): e.w(m+0x30+4*i,fl(v))
def lejos():
    n=0
    for k in range(15):
        b=0x7e8c00+0x750*k
        if e.u(b+0x48):
            n+=1
            for o in(0x19c,0x1a4): e.w(b+o,fl(-20000.))
            for q in MO.setdefault(k,[p for i in range(0,0x750,4) for p in[e.u(b+i)] if 0x8000000<p<0xc000000 and i>0x180 and abs(struct.unpack('<f',e.b(p+0x30,4))[0])>300]):
                for o in(0x30,0x38): e.w(q+o,fl(-20000.))
    return n
MO={}
print('enemigos',lejos())
t0=time.time()
while time.time()-t0<float(sys.argv[5] if len(sys.argv)>5 else 2):
    for i in range(0,32,4): e.w(0x7d24b0+i,0xffffffff)
    lejos(); time.sleep(.01)
print('mascara',e.b(0x7d24b0,0x80).hex(' ',2)); print('celda',e.u(0x7642ec),e.u(0x7642e8))
