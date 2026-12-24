# llena.py ID : ocupa todas las ranuras de Persona (para la pantalla de descartar)
from monton import *
import sys,struct
e=Emu(sys.argv[1]); b=e.b(0x797f8c,0x30)
for i in range(12):
    a=0x797f8c+i*0x30
    if not e.u(a)&1:
        for k in range(0,0x30,4): e.w(a+k,struct.unpack_from('<I',b,k)[0])
        e.w(a,1|((20+i)<<16))
