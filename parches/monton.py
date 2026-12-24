# monton.py ID : lo que hay reservado en la memoria pequeña del juego (sdkMalloc) y tareas vivas
import sys,struct; sys.path.insert(0,'/ruta/al/proyecto/work')
from emu import Emu
def mapa(e):
    b,fin,n,us=[e.u(a) for a in(0x764c04,0x764c00,0x764bfc,0x764bf4)]; d=e.b(b,n*8); t=sorted((a,s) for a,s in struct.iter_unpack('<II',d) if s); return b,fin,n,us,t
def tareas(e):
    r=[]
    for h in(0x764adc,0x764ae8,0x764af4):
        p=e.u(h);k=0
        while p and k<200:
            d=e.b(p,0x54); r.append((d[:24].split(b'\0')[0].decode('latin1'),struct.unpack_from('<I',d,0x1c)[0]&15,hex(struct.unpack_from('<I',d,0x34)[0]),hex(p))); p=struct.unpack_from('<I',d,0x3c)[0]; k+=1
    return r
if __name__=='__main__':
    e=Emu(sys.argv[1]); b,fin,n,us,t=mapa(e); print('zona',hex(b),fin-b,'usado',us,'bloques',len(t)); print([(hex(a-b),s) for a,s in t if s>3000])
    print([x for x in tareas(e) if x[2]=='0x3003f4' or len(sys.argv)>2])
