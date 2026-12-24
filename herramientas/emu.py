# emu.py ID salto CAT VAL | lee DIR [n] | pon DIR VAL : toca la memoria del juego en un emulador ya abierto
import sys,os,struct,subprocess as sp,time
sys.path.insert(0,'/ruta/al/proyecto/work')
from p4 import mem,B
class Emu:
    def __init__(s,ID):
        s.pid=None
        for p in sp.run(['pgrep','-f','AppRun.wrapped'],capture_output=True,text=True).stdout.split():
            try:
                if f'/h_{ID}/' in open(f'/proc/{p}/cmdline').read(): s.pid=int(p)
            except OSError: pass
        s.f=open(f'/proc/{s.pid}/mem','r+b',0); s.base=None; pat=bytes(mem[0x5efe50-B:0x5efe50-B+40])
        for l in open(f'/proc/{s.pid}/maps'):
            a,b=[int(x,16) for x in l.split()[0].split('-')]
            if 'rw' not in l or not (100<<20)<=b-a<=(600<<20): continue
            q=a
            while q<b and s.base is None:
                try: s.f.seek(q); d=s.f.read(min(8<<20,b-q))
                except OSError: break
                i=d.find(pat)
                if i>=0:
                    s.base=q+i-0x5efe50
                    if not 300<s.u(0x939048)<1000000: s.base=None
                q+=(8<<20)-64
            if s.base is not None: break
        assert s.base is not None,'sin memoria'
    hb=None
    def b(s,a,n):
        if a>=0x08000000:
            if s.hb is None: s._monton()
            s.f.seek(s.hb+a); return s.f.read(n)
        s.f.seek(s.base+a); return s.f.read(n)
    def _monton(s): # el monton esta en otra parte: lo ubico votando con los enlaces entre tareas conocidas
        import collections
        NO=[b'fontMan',b'clear ot',b'MsgAssist',b'CalcMsgMng',b'itfMsgEff',b'sequence observer',b'loadingProc',b'bustup',b'mainDraw(drawOt)',b'nLine']; H=[]
        for l in open(f'/proc/{s.pid}/maps'):
            a,b=[int(x,16) for x in l.split()[0].split('-')]
            if 'rw' not in l or not (30<<20)<=b-a<=(1200<<20): continue
            o=a
            while o<b:
                try: s.f.seek(o); d=s.f.read(min(16<<20,b-o)+0x60)
                except OSError: break
                if not d: break
                for n in NO:
                    i=d.find(n+b'\0')
                    while i>=0:
                        if i+0x54<=len(d) and struct.unpack_from('<I',d,i+0x18)[0]==sum(n): H.append((o+i,struct.unpack_from('<I',d,i+0x3c)[0],struct.unpack_from('<I',d,i+0x40)[0]))
                        i=d.find(n+b'\0',i+1)
                o+=16<<20
        c=collections.Counter(p-n for p,_,_ in H for _,a,b in H for n in(a,b) if n and (p-n-s.base)&0xfff==0)
        assert c,'sin monton'
        s.hb,k=c.most_common(1)[0]; assert k>3,('sin monton',c.most_common(3))
    def u(s,a): return struct.unpack('<I',s.b(a,4))[0]
    def w(s,a,v):
        if a>=0x08000000 and s.hb is None: s._monton()
        s.f.seek((s.hb if a>=0x08000000 else s.base)+a); s.f.write(struct.pack('<I',v&0xffffffff))
    def salta(s,c,v):
        s.w(0x939068+0x28,0); s.w(0x939068+0x24,v); s.w(0x939068+0x20,c); t=time.time()
        while s.u(0x939068+0x20)!=0xffffffff:
            time.sleep(.01)
            if time.time()-t>25: return False
        return True
if __name__=='__main__':
    e=Emu(sys.argv[1]); o=sys.argv[2]; n=lambda k:int(sys.argv[k],0)
    if o=='salto': print(e.salta(n(3),n(4)))
    elif o=='pon': e.w(n(3),n(4))
    else: d=e.b(n(3),4*(n(4) if len(sys.argv)>4 else 1)); print([hex(x) for x in struct.unpack(f'<{len(d)//4}I',d)])
