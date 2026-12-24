# haz72.py : wiki.bin con 72 vistas por Persona (formato WIK3); reutiliza las laminas de la wiki.bin de 24 vistas
import struct,os,subprocess,sys,time
import haz_wiki as hw
from dib import escribe
from lamina import cuadros
from concurrent.futures import ProcessPoolExecutor
N=72; hw.N=N; T='/ruta/al/proyecto/w72/'; os.makedirs(T,exist_ok=True); hw.O=T; VIEJA='../../entrega/anterior_v12/wiki.bin' if 0 else '../wiki/wiki.bin'
def uno(a):
    pos,i=a; f=T+f'PS{i:03X}'
    with open(VIEJA,'rb') as h: h.seek(pos); cab=h.read(512+66560)
    escribe(f'PS{i:03X}.RMD',f+'.m'); subprocess.run(['./ras',f+'.m',f+'.rgba','136','176',str(N)],check=True,timeout=120); os.remove(f+'.m')
    _,p,fr=hw.uno(i); os.remove(f+'.rgba'); p,fr=cuadros(p,fr); o=512+4*(N+1)+512+66560; of=[]
    for x in fr: of.append(o); o+=len(x)
    of.append(o); d=cab+p+struct.pack(f'<{N+1}I',*of)+b''.join(fr); return d+b'\0'*(-len(d)%4),max(map(len,fr))
if __name__=='__main__':
    h=open(VIEJA,'rb'); m,n,_,_=struct.unpack('<4sIII',h.read(16)); F=[struct.unpack('<IHBB',h.read(8)) for _ in range(n)]; t=time.time()
    if len(sys.argv)>1: F=F[:int(sys.argv[1])]; n=len(F)
    S='../wiki/wiki72.bin' if len(sys.argv)<2 else T+'prueba.bin'; pos=16+8*n; idx=b''; mx=0
    with ProcessPoolExecutor(4) as ex, open(S,'wb') as g:
        g.write(b'\0'*pos)
        for (_,i,a,v),(d,q) in zip(F,ex.map(uno,[x[:2] for x in F])): idx+=struct.pack('<IHBB',pos,i,a,v); g.write(d); pos+=len(d); mx=max(mx,q)
        g.seek(0); g.write(struct.pack('<4sIII',b'WIK3',n,mx,N)+idx)
    print(n,'personas',pos,'bytes; mayor vista',mx,'en',round(time.time()-t),'s')
