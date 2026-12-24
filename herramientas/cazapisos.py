# cazapisos.py ID PANT BUILD seg semilla [arr] : salta entre pisos de mazmorra sin parar; si se para, espera y enseña la traza STUCK del registro
import sys,time,os,random,json,subprocess as sp
from monton import *
I,P,BU,T,SE=sys.argv[1:6]; arr='arr' in sys.argv; random.seed(int(SE)); S='/ruta/al/proyecto/'; L=f'{S}h_{I}/azahar-emu/sdmc/p4_3ds.log'; en=dict(os.environ,PANT=P,SUF=I,DISPLAY=P)
def nuevo(): sp.run(['./pru.sh',BU,I,P],stdout=sp.DEVNULL,stderr=sp.DEVNULL,timeout=120); return Emu(I)
try: e=Emu(I); e.u(0x939048)
except Exception: e=nuevo()
M=json.load(open('menu.json'))['3']; t0=time.time(); n=0; out=open(f'../dia/cp_{I}.txt','a',buffering=1); ant=0
while time.time()-t0<float(T):
    v=random.choice(M); n+=1; l0=os.path.getsize(L); gl=f'{S}h_{I}/azahar-emu/log/azahar_log.txt'; g0=os.path.getsize(gl); e.salta(3,v); f=e.u(0x939048); tu=ti=time.time(); mal=0; k=0
    while time.time()-ti<(9 if arr else 4.5):
        time.sleep(.15); k+=1
        try: g=e.u(0x939048)
        except Exception as x: mal='CAIDO'; break
        if g!=f: f=g; tu=time.time()
        elif time.time()-tu>5: mal='PARADO'; break
        if arr and time.time()-ti>4 and k%4==0: sp.run(['python3','mando.py','arr:.5'],env=en)
    if mal:
        if mal=='PARADO':
            try:
                p=e.u(0x764b00); import struct
                if p:
                    d=e.b(p,0x54); w=struct.unpack('<21I',d); q=w[14]; out.write(f"TAREA {d[:24].split(bytes(1))[0]} f={w[12]:x} fin={w[13]:x} dat={q:x} est={w[7]&15} t={w[10]} [{' '.join(f'{x:x}' for x in struct.unpack('<32I',e.b(q,128))) if q>0x8000000 else ''}]\n")
                else: out.write('TAREA ninguna\n')
            except Exception as x: out.write('TAREA? '+repr(x)[:80]+'\n')
            r=sp.run(['timeout','12','python3','pilon.py',I],capture_output=True,text=True); x=r.stdout; out.write('PILON KB '+str(x.count('#'))+' primer hueco '+str(x.split("'")[-2].find('.') if "'" in x else -1)+'\n')
            import re; from ref import fn; f_=open(gl,errors='replace'); f_.seek(g0); o=[]; vv=set(); nn=0
            for l in f_:
                m=re.search(r'\[ *([\d.]+)\].*unmapped (\w+) @ 0x(\w+) at PC 0x(\w+)',l)
                if not m: continue
                nn+=1; k_=(m[4],m[2])
                if k_ in vv: continue
                vv.add(k_)
                if len(vv)<30: o.append(f"{m[1]} {m[2][0]}{m[2][-2:]} {m[3].lstrip('0')} pc{m[4][2:]}<{fn(int(m[4],16)):x}>" if int(m[4],16)<0x4af000 else f'{m[1]} {m[3]} pc{m[4]}')
            out.write(f'INVALIDOS {nn} PRIMEROS {o}\n')
            r=sp.run(['timeout','25','python3','pila.py',I],capture_output=True,text=True); out.write('PILA\n'+'\n'.join(x[-900:] for x in r.stdout.split('\n')[:3])+'\n')
        time.sleep(3 if 'deja' in sys.argv else 14); t=open(L,errors='replace').read()[max(0,l0-100):]; s=[x for x in t.split('\n') if 'STUCK' in x or 'CRASH' in x]
        out.write(f'{mal} {ant}->{v} tras {n} saltos, {time.time()-ti:.0f}s; {s[:2]}\n  ...{" | ".join([x for x in t.split(chr(10)) if x.strip() and x.strip()!="[game]"][-5:])[:500]}\n')
        try: out.write('  sigue parado '+str(e.u(0x939048)==f)+'\n')
        except Exception: out.write('  proceso muerto\n')
        if 'deja' in sys.argv: out.write('DEJADO\n'); sys.exit()
        e=nuevo()
    if not mal:
        import re
        f_=open(gl,errors='replace'); f_.seek(g0); R=[]
        for op,ad,pc in re.findall(r'unmapped (\w+) @ 0x(\w+) at PC 0x(\w+)',f_.read()):
            x=f'{int(pc,16):x}:{ad.lstrip("0")}'
            if x not in R: R.append(x)
        if R:
            t=open(L,errors='replace').read()[max(0,l0-1500):]; q=e.u(0x762ea0); th=e.u(0x76432c)
            out.write(f'NULOS {ant}->{v} major {e.u(q)&0xffff} tema {th} modelos {e.u(q+0x24)} {[hex(e.u(q+0x28+4*j)) for j in range(9)]} {R[:7]} || {" | ".join(x[:60] for x in t.split(chr(10)) if "JUMP" in x or "procedure start" in x)}\n')
    ant=v
out.write(f'{n} saltos en {time.time()-t0:.0f}s\n')
