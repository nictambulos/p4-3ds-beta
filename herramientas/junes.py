# junes.py ID PANT vueltas : entrada oeste -> ascensor -> patio de comidas, y mira el registro
import sys,time,random,subprocess as sp,os
from monton import *
I,P,N=sys.argv[1:4]; e=Emu(I); S=f'/ruta/al/proyecto/h_{I}/azahar-emu/'; en=dict(os.environ,PANT=P,SUF=I)
m=lambda *a: sp.run(['python3','mando.py',*a],env=en)
lg=lambda: open(S+'sdmc/p4_3ds.log',errors='replace').read(); iv=lambda: open(S+'log/azahar_log.txt',errors='replace').read().count('unmapped')
if len(sys.argv)>4: e.salta(1,7); time.sleep(4); e.w(0x940b74,1); e.w(0x939068,1); time.sleep(3)
for k in range(int(N)):
    try:
        e.salta(1,12); time.sleep(5); a=lg().count('<go_foodcourt>'); t0=time.time(); n=len(lg())
        while time.time()-t0<22 and lg().count('procedure start <go_')<=lg()[:n].count('procedure start <go_'): m(random.choice(['arr:.5','arr:.4','arr+der:.3','der:.2','arr+izq:.25','aba:.2']),'a:.08')
        for z in range(6): m('a:.08'); time.sleep(.6)
        time.sleep(5); f=e.u(0x939048); time.sleep(.6); f2=e.u(0x939048); L=lg()[n:]
        print(I,k,'fue' if '<go_' in L else 'no llego',f2-f,'cuadros; patio' if 'F009_001.P01' in L else 'cuadros','| malos',L.count('TEXCACHE bad'),'inval',iv(),[x[:80] for x in L.split('\n') if 'STUCK' in x or 'ASSERT' in x][:3],flush=True)
    except Exception as x: print(I,k,'CAIDO',repr(x)[:80]); break
