# trasp.py ID PANT BUILD seg semilla : salta desde un combate (en cualquier momento) a otro sitio; cuenta avisos del gestor de mensajes, invalidos y ventanas que quedan
import sys,time,os,struct,random,json,subprocess as sp
from monton import *
I,P,BU,T,SE=sys.argv[1:6]; random.seed(int(SE)); S=f'/ruta/al/proyecto/h_{I}/azahar-emu/'
sp.run(['./pru.sh',BU,I,P],stdout=sp.DEVNULL,stderr=sp.DEVNULL); e=Emu(I); M=json.load(open('menu.json')); t0=time.time(); n=0
if 'wiki' in sys.argv: e.salta(1,7); time.sleep(5); e.w(0x940b74,1); e.w(0x939068,1)
def toca():   # siguiente Persona tocando la flecha
    if 'wiki' in sys.argv: sp.run(['python3','toca.py',random.choice(['110:228','110:228','20:228','285:226'])],env=dict(os.environ,PANT=P,SUF=I),stdout=sp.DEVNULL)
try:
    while time.time()-t0<float(T):
        a=random.choice(M['0']) if n else 357; e.salta(0,a); time.sleep(random.uniform(1.5,7)); c=random.choice('0123') if n else '3'; v=random.choice(M[c]) if n else 3; e.salta(int(c),v); 
        for z in range(9):
            time.sleep(.55)
            if 'wiki' in sys.argv: toca()
        n+=1
except Exception as x: print('CAIDO',repr(x)[:60],a,c,v)
L=open(S+'sdmc/p4_3ds.log',errors='replace').read(); import re; R=[int(x) for x in re.findall(r'linear (\d+) KB',L)]; print('linear min',min(R[2:]),'texturas',L.count('texture memory f'),re.findall(r'ABAJO.*',L)[-2:]); print(BU,'saltos',2*n,'mensajes',L.count('itfMesManager.c:'),'STUCK',L.count('STUCK'),'invalidos',open(S+'log/azahar_log.txt',errors='replace').read().count('unmapped'),'ventanas',[k for k in range(9,64) if e.u(0x8817e0+32*k+0x28)])
