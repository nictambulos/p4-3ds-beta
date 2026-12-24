# cale.py PANT ID BUILD semilla n : salto cualquiera, luego Calendario; mira si el cambio de dia se queda a medias
import sys,time,struct,os,random,subprocess as sp; sys.path.insert(0,'/ruta/al/proyecto/work')
from monton import *
PANT,ID,BU,SE,N=sys.argv[1:6]; random.seed(int(SE)); W='/ruta/al/proyecto/work/'; LG=f'/ruta/al/proyecto/h_{ID}/azahar-emu/sdmc/p4_3ds.log'
def nuevo(): sp.run([W+'pru.sh',BU,ID,PANT],stdout=sp.DEVNULL,stderr=sp.DEVNULL); return Emu(ID)
def seq(): q=struct.unpack('<I',e.b(e.u(0x764298)+0x38,4))[0]; return ['%x'%x for x in struct.unpack('<6I',e.b(q,24))]
def esp(n):
    f=e.u(0x939048); t0=time.time()
    while e.u(0x939048)<f+n and time.time()-t0<30: time.sleep(.02)
e=nuevo(); MX={0:602,1:15,2:872,3:160,4:7}; mal=0; H=[]
for k in range(int(N)):
    c=random.choice([0,1,2,2,2,3,4]); v=random.randrange(MX[c]); a=e.salta(c,v); esp(170); l0=os.path.getsize(LG); s0=seq(); b=e.salta(4,3); esp(170); s1=seq(); H.append((c,v))
    if s1[1]=='ffffffff' or not a or not b:
        time.sleep(4); s2=seq()
        if s2[1]=='ffffffff' or not a or not b:
            mal+=1; print(k,H[-6:],a,b,s0,s1,s2,'dia',e.u(0x940cd8),'tareas',[t[0] for t in tareas(e)][:60],flush=True); t=[x for x in open(LG,errors='replace').read()[l0:].splitlines() if x.strip()!='[game]' and 'remove tex' not in x and '+-' not in x]; print('   ','\n    '.join(x[:140] for x in t[-25:]),flush=True); e=nuevo(); H=[]
print('calendarios',N,'atascados',mal); sp.run([W+'para.sh',ID])
