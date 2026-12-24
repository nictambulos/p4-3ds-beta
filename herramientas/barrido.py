# barrido.py ID PANT BUILD parte partes : recorre TODAS las entradas (peleas, escenas, mazmorras, lugares, mapas) de su tramo.
# Semi trucos solo aqui: enemigos con 1 de vida, combate en AUTO, A pulsada en los textos. Resultado en dia/ba_ID.txt; fotos en dia/ba/
import sys,time,re,os,struct,subprocess as sp
from monton import *
from PIL import Image
I,P,BU,k0,n0=sys.argv[1:6]; S='/ruta/al/proyecto/'; W=S+'work/'; R=f'{S}dia/ba_{I}.txt'; FO=S+'dia/ba/'; os.makedirs(FO,exist_ok=True)
L=f'{S}h_{I}/azahar-emu/sdmc/p4_3ds.log'; en=dict(os.environ,PANT=P,SUF=I,DISPLAY=P); MX={0:602,2:872,3:200,4:7,1:15}
T=[(c,v) for c in(2,0,3,4,1) for v in range(MX[c])]; import json; MN=json.load(open('menu.json')); T=[(c,v) for c,v in T if v in MN[str(c)]]; T=T[int(k0)*len(T)//int(n0):(int(k0)+1)*len(T)//int(n0)]
SOLO=[x for x in sys.argv[6:] if x!='resto']; T=[tuple(map(int,x.split(':'))) for x in SOLO] or T
hechas={l.split(' ')[0] for l in open(R)} if os.path.exists(R) and not SOLO else set(); out=open(R,'a',buffering=1)
def todas(): return {l.split(' ')[0] for f in os.listdir(S+'dia') if re.fullmatch(r'ba_t\d\.txt',f) for l in open(S+'dia/'+f)}
if len(sys.argv)>6 and sys.argv[6]=='resto': SOLO=[]; T=T[::-1]   # ayudante: empieza por el final del tramo
def tec(*a): sp.run(['python3','mando.py',*a],env=en)
def foto():
    d=sp.run(['xwd','-root','-silent'],capture_output=True,env=en).stdout; H=struct.unpack('>25I',d[:100]); o=H[0]+H[19]*12; bl=H[12]; q=H[11]//8
    return Image.frombytes('RGB',(400,240),b''.join(d[o+y*bl:o+y*bl+400*q] for y in range(240)),'raw','BGRX' if q==4 else 'BGR')
def nuevo():
    for _ in range(3):
        try: sp.run([W+'pru.sh',BU,I,P],stdout=sp.DEVNULL,stderr=sp.DEVNULL,timeout=120); e=Emu(I); e.u(0x939048); return e
        except Exception: time.sleep(3)
def vida1(e):
    b=e.u(0x76449c); lenta=0; men=0
    if not b: return 0,0,0
    p=e.u(b+0x180); c=0
    while p>0x8000000 and c<9:
        d=e.u(p+0xa64); q=e.u(d+8)
        if q&0xffff>1: e.w(d+8,q&0xffff0000|1)
        p=e.u(p+0xa6c); c+=1
    p=e.u(b+0x174); c=0
    while p>0x8000000 and c<14:
        s,f=e.u(p+0xc)&0xffff,e.u(p+0x1c)
        if s in(4,5,6,7) and f>50: men=1
        if s not in(0,1,2,3,4,5,6,7,0x23) and f<1000000: lenta=max(lenta,f)
        p=e.u(p+0x450); c+=1
    return 1,men,lenta
e=nuevo()
for c,v in T:
    n=f'{c}:{v}'
    if n in hechas or (not SOLO and n in todas()): continue
    try: l0=os.path.getsize(L)
    except OSError: l0=0
    est='bien'; nota=''; t0=time.time(); f0=0
    try:
        ok=e.salta(c,v); f0=fu=e.u(0x939048); tu=time.time(); meta={0:1500,2:900,3:500,4:400,1:300}[c]; k=0; visto=0; lmax=0; auto=0; fm=None; mal=0; tv=0; z=(0,255)
        while time.time()-t0<{0:32,2:26,3:26}.get(c,16):
            time.sleep(.12); k+=1; f=e.u(0x939048)
            if f!=fu: fu=f; tu=time.time()
            elif time.time()-tu>9: est='PARADO'; break
            if f-f0>meta and time.time()-t0>3:
                if c==0 or time.time()-t0<tv: 
                    if c==0: break
                    continue
                tv=time.time()-t0+1; h=foto().crop((0,30,300,210)).convert('L').resize((60,36)); z=h.getextrema()
                if z[1]-z[0]>=16: break
                if c==2: tec('a:.05')
            if c==0:
                try: a,m,l=vida1(e); mal=0
                except OSError:
                    a=m=l=0; mal+=1
                    if mal>40: raise
                lmax=max(lmax,l)
                if a: visto=1
                elif visto: nota='ganada'; break
                if m and time.time()-auto>2.5: auto=time.time(); fm=fm or foto(); tec('x:.08')
                elif k%12==0 and time.time()-auto>1: tec('a:.05')
            elif c==2 and k%5==0: tec('a:.05')
            elif c in(3,4) and k%6==0: tec('arr:.4')
        if not ok and est=='bien': est='NOSALTA'
        if c and z[1]-z[0]<16 and est=='bien': est='VACIO'
        if c==0 and not visto and est=='bien': nota='sin combate'
        if lmax>2500: est='LENTA%d'%lmax
        if fu-f0<60 and est=='bien': est='DESPACIO'
    except Exception as x: est='CAIDO'; nota=repr(x)[:50]
    try: t=open(L,errors='replace').read()[max(0,l0-50):]
    except OSError: t=''
    av=sorted(set(re.findall(r'(?:CRASH|STUCK|malloc error|MALLOC FAILED|abort|Data abort|Unmapped)[^\n]{0,70}',t)))[:3]
    im=None
    try: im=foto(); fm and fm.resize((200,120)).save(f'{FO}p_{v:03d}.jpg',quality=75); g=im.resize((100,60)).convert('L'); h=g.histogram(); osc=sum(h[:12])/6000; im.resize((200,120)).save(f'{FO}{c}_{v:03d}.jpg',quality=70)
    except Exception: osc=-1
    out.write(f"{n} {est} {nota} fr{e and fu-f0 if f0 else 0} {time.time()-t0:.0f}s osc{osc:.2f} {av if av else ''}\n")
    if est in('PARADO','CAIDO','NOSALTA') or any('CRASH' in x or 'STUCK' in x for x in av):
        if est=='PARADO':
            try: r=sp.run(['timeout','40','python3','atasco.py',I],capture_output=True,text=True,env=en); open(f'{S}dia/ba/{c}_{v:03d}.hilos','w').write(r.stdout+r.stderr)
            except Exception: pass
        try: open(f'{S}dia/ba/{c}_{v:03d}.log','w').write(t[-6000:])
        except OSError: pass
        e=nuevo()
out.write('FIN\n'); sp.run([W+'para.sh',I])
