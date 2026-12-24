# cofre.py ID [k] : lleva al protagonista junto al cofre k del piso
import sys,math
from monton import *
def lista(e,t): return e.u(e.u(e.u(0x762ea0)+8)+4*t)
def cofres(e):
    r=[]
    for k in range(8):
        a=0x7e80a8+0x168*k; w=struct.unpack('<90I',e.b(a,0x168)); f=struct.unpack('<90f',e.b(a,0x168))
        if w[82]: r.append((a,f[82],f[83],f[84],f[85],w[0]))
    return r
if __name__=='__main__':
    e=Emu(sys.argv[1]); print(cofres(e)); 
    for t in range(1,12) if len(sys.argv)<3 else ():
        u=lista(e,t)
        if u<0x8000000: continue
        w=struct.unpack('<100I',e.b(u,400)); print(t,hex(u),[hex(x) for x in w[:24]])
        for i,p in enumerate(w):
            if 0x8000000<p<0xc000000:
                try: d=e.b(p,0x140)
                except Exception: continue
                f=struct.unpack('<80f',d)
                for j in range(78):
                    if 1000<abs(f[j])<60000 and abs(f[j+1])<900 and 1000<abs(f[j+2])<60000: print('   ',i*4,hex(p),'+%x'%(j*4),[round(x,1) for x in f[j:j+3]])
    if len(sys.argv)>2:
        k=int(sys.argv[2]); d=float(sys.argv[3]) if len(sys.argv)>3 else 220; a,x,y,z,g,_=cofres(e)[k]; m=e.u(lista(e,1)+0x164)
        off=float(sys.argv[4]) if len(sys.argv)>4 else 0; t=math.radians(g+off); P=(x+d*math.sin(t),y,z+d*math.cos(t))
        for i,v in enumerate(P): e.w(m+0x30+4*i,struct.unpack('<I',struct.pack('<f',v))[0])
        print('a',P)
