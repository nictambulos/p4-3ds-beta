# choque.py ID PANT BUILD seg semilla : camina hasta un encuentro, salta en una fase al azar y comprueba que no quede pelea viva ni se pare
import sys,time,random,json,subprocess as sp
sys.argv,A=['x','no','no','0','0'],sys.argv
from monton import *
import struct,os
I,P,BU,T,SE=A[1:6]; random.seed(int(SE)); en=dict(os.environ,PANT=P,SUF=I,DISPLAY=P)
def nuevo(): sp.run(['./pru.sh',BU,I,P],stdout=sp.DEVNULL,stderr=sp.DEVNULL); return Emu(I)
def ctl(e):
    for h in(0x764adc,0x764af4,0x764ae8):
        p=e.u(h); k=0
        while p>0x8000000 and k<200:
            d=e.b(p,0x54)
            if struct.unpack_from('<I',d,0x30)[0]==0x29ca08: q=struct.unpack_from('<I',d,0x38)[0]; return e.u(q),e.u(q+4)
            p=struct.unpack_from('<I',d,0x3c)[0]; k+=1
    return 0,0
e=nuevo(); t0=time.time(); M=json.load(open('menu.json')); out=open(f'../dia/ch_{I}.txt','a',buffering=1); n=bien=0
while time.time()-t0<float(T):
  try:
    v=random.choice([20,25,28,40,43,62,88,89,102,105,125,142,145]); e.salta(3,v); time.sleep(4); t=time.time(); pr=None; ob=random.choice([2,5,8,11,11,13,16]); f=(0,0); hubo=0
    while time.time()-t<22:
        if pr is None or pr.poll() is not None: pr=sp.Popen(['python3','mando.py',random.choice(['arr:1.2','arr:1.6','der+arr:.6','izq+arr:.6'])],env=en)
        f=ctl(e); 
        if f[0] and ob<=f[1]<100: hubo=1; break
        time.sleep(.004)
    if not hubo: continue
    if ob==11: time.sleep(random.choice([0,.3,2.5]))
    c=random.choice([0,1,1,2,3,3,3,4]); w=random.choice(M[str(c)]); n+=1; f=ctl(e); e.w(0x93908c,w); e.w(0x939090,0); e.w(0x939088,c); g0=g=e.u(0x939048); tu=ti=time.time(); r='bien'
    while time.time()-ti<11:
        time.sleep(.1); x=e.u(0x939048)
        if x!=g: g=x; tu=time.time()
        elif time.time()-tu>5: r='PARADO'; break
    s=e.u(e.u(0x764298)+0x38); b=e.u(0x76449c)
    if r=='bien' and b and e.u(s+4)!=6: r='FANTASMA'
    out.write(f'{r} piso {v} fase {f} -> {c}:{w} seq {e.u(s+4)} pelea {bool(b)} cuadros {g-g0}\n')
    if r!='bien': e=nuevo()
  except Exception as x: out.write('CAIDO '+repr(x)[:60]+f' piso {v} fase {f}\n'); e=nuevo()
out.write(f'fin {n}\n')
