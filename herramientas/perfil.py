# perfil.py ID CAT:VAL muestras : muestrea el PC del hilo principal con el depurador del emulador (abrir con GDB=1)
import socket,time,sys,collections,re,pickle
from monton import *
from ref import fn
I,CV,N=sys.argv[1:4]; N=int(N); cs=lambda b:b'$'+b+b'#%02x'%(sum(b)&255)
s=socket.create_connection(('127.0.0.1',24689),3); s.settimeout(3); buf=b''
def rx():
    global buf
    while 1:
        i=buf.find(b'#')
        if i>=0 and len(buf)>=i+3: r=buf[:i]; buf=buf[i+3:]; s.send(b'+'); return r
        buf+=s.recv(4096)
s.send(cs(b'?')); rx(); s.send(cs(b'c')); e=Emu(I)
if ':' in CV: c,v=map(int,CV.split(':')); e.salta(c,v); time.sleep(9)
H=[]; h=lambda x:int.from_bytes(bytes.fromhex(x.decode()),'little'); f0=e.u(0x939048); t0=time.time()
for i in range(N):
    s.send(b'\x03')
    try: a=rx()
    except Exception: s.send(cs(b'c')); continue
    m=re.search(rb'0f:(\w{8});0d:(\w{8});0e:(\w{8});thread:(\d+)',a); s.send(cs(b'c')); time.sleep(.045)
    if m: H.append((h(m[1]),h(m[3]),int(m[4])))
print(CV,len(H),'muestras',round(time.time()-t0,1),'s cuadros',e.u(0x939048)-f0); pickle.dump(H,open(f'../dia/pf_{CV.replace(":","_")}.pkl','wb'))
A=[x for x in H if not 0x48e000<=x[0]<0x48f000]; print('ocupado',len(A),collections.Counter(x[2] for x in H)); C=collections.Counter(fn(p) for p,_,_ in A if 0x100000<=p<0x4af000)
print(' '.join(f'{f:x}:{100*n/max(1,len(A)):.1f}' for f,n in C.most_common(34)))
