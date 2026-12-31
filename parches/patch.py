import sys,struct; sys.path.insert(0,'/ruta/al/proyecto/work')
from p4 import *
import keystone as K
ks=K.Ks(K.KS_ARCH_ARM,K.KS_MODE_ARM)
def asm(t,a):
    import re
    assert not re.search(r'\bldr\w*\s+\w+\s*,\s*=',re.sub(r'"[^"]*"','',t)),'keystone ignora ldr rX,=valor: usar .word'
    # el emulador acepta instrucciones que la 3DS (ARMv6K + VFPv2) no tiene y alli cierran el juego: no dejar que entren
    x=re.search(r'(?im)^\s*(?:\w+:\s*)?(vmov\S*\s+[sd]\d+\s*,\s*#.*|(?:movw|movt|ubfx|sbfx|bfi|bfc|mls|sdiv|udiv|rbit|vfm|vfnm|dmb|dsb|isb|vdup|vld\d|vst\d)\w*\b.*)',t)
    assert not x,'la 3DS no tiene esta instruccion: '+x[1]
    return bytes(ks.asm(t,a)[0])
CAVE=B+((cs+15)&~15)
SH=0x60000     # cuanto crece el programa (el relleno vacio da para 0x9d000)
FRO=0x4bbf60  # fin de las constantes de verdad (lo demas es relleno)
EXTRA=0x1600  # memoria extra en cero para mis variables (0x98e480..)
class P:
    def __init__(s): s.code=bytearray(raw[hs+3*rh:hs+3*rh+cs]); s.cave=bytearray(CAVE-B-cs); s.dat=bytearray(raw[hs+3*rh+cs:]); dat=1
    def here(s): return B+cs+len(s.cave)
    def add(s,t):
        a=s.here(); s.cave+=asm(t,a); return a
    def data(s,b):
        a=s.here(); s.cave+=b+b'\0'*(-len(b)%4); return a
    def put(s,a,t,old=None):
        c=asm(t,a); assert not any(x in relocs for x in range(a,a+len(c),4)); s.code[a-B:a-B+len(c)]=c
    def save(s,fn):
        # el programa crece SH bytes a costa del relleno vacio del final de las constantes; los datos del juego no se mueven
        ncs=al(cs)+SH; assert cs+len(s.cave)<=ncs,'no cabe'; code=bytearray((bytes(s.code)+bytes(s.cave)).ljust(ncs,b'\0')); d=s.dat
        assert not any(d[rs-SH:rs]) and al(rs)==rs
        for q in relocs:
            if q<RO: o=q-B; m=code
            else: o=q-RO; m=d
            v,=struct.unpack_from('<I',m,o); a=v&0x0fffffff
            if al(cs)<=a<=FRO-B: struct.pack_into('<I',m,o,v+SH)
            else: assert a<al(cs) or a>=al(cs)+al(rs),hex(q)
        h=bytearray(raw[:hs+3*rh]); struct.pack_into('<II',h,16,ncs,rs-SH); struct.pack_into('<II',h,24,ds+EXTRA,bss+EXTRA)
        if hs>32:  # smdh/romfs desplazados
            raise SystemExit('cabecera extendida')
        out=bytes(h)+bytes(code)+bytes(d[:rs-SH])+bytes(d[rs:])
        open(fn,'wb').write(out); print('escrito',fn,len(out),'cueva',len(s.cave))
    def archivo(s,carpeta,nombre): D='/ruta/al/proyecto/'; return s.data(open(D+carpeta+'/'+nombre,'rb').read())   # datos propios dentro del programa
    def modulo(s,carpeta,fuente,opt='-Os',defs=(),**sym):
        """compila un .c y lo agrega al final del programa; devuelve sus funciones"""
        import subprocess,re,os
        D='/ruta/al/proyecto/'; T=D+carpeta+'/_'+str(os.getpid())
        t=open(D+carpeta+'/'+fuente).read()
        t=re.sub(r'\b0x[0-9a-fA-F]{6}\b',lambda m:hex(int(m[0],16)+SH) if RO<=int(m[0],16)<FRO else m[0],t); open(T+'.c','w').write(t)
        Z=D+'zigdl/ziglang/zig'
        try:
            subprocess.run([Z,'cc','-target','arm-freestanding-eabihf','-mcpu=mpcore','-marm',opt,'-fno-builtin','-ffreestanding','-fno-sanitize=all','-fno-unwind-tables','-fno-stack-protector','-fno-math-errno',*defs,'-c',T+'.c','-o',T+'.o'],check=True)
            open(T+'.ld','w').write(''.join(f'{k} = {hex(v)};\n' for k,v in sym.items())+'SECTIONS{ /DISCARD/ : {*(.ARM.*) *(.comment) *(.note*)} .X '+hex(s.here())+' : {'+' '.join(f'*(.{c} .{c}.*)' for c in 'abcrst')+' *(.text .text.*) *(.rodata .rodata.*)} }')
            r=subprocess.run([Z,'ld.lld','-T',T+'.ld',T+'.o','-o',T+'.elf'],capture_output=True,text=True)
            if r.returncode: raise SystemExit(r.stderr)
            e=open(T+'.elf','rb').read()
        finally:
            for x in ('.c','.o','.ld','.elf'):
                if os.path.exists(T+x): os.remove(T+x)
        so,=struct.unpack_from('<I',e,32); sn,=struct.unpack_from('<H',e,48); sh=[struct.unpack_from('<10I',e,so+40*i) for i in range(sn)]
        xs=[x for x in sh if x[2]&2 and x[5]]; assert len(xs)==1 and xs[0][3]==s.here() and xs[0][1]==1,[(hex(x[3]),x[5],x[1]) for x in xs]
        sy=[x for x in sh if x[1]==2][0]; st=sh[sy[6]][4]; R={}
        for i in range(sy[5]//16): nm,va,_,_,_,_=struct.unpack_from('<IIIBBH',e,sy[4]+16*i); R[e[st+nm:e.index(b'\0',st+nm)].decode()]=va
        s.data(e[xs[0][4]:xs[0][4]+xs[0][5]]); print('modulo',fuente,xs[0][5]); return R
