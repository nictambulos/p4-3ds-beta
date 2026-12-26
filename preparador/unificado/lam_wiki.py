# saca las laminas (texto y dibujo) de una wiki.bin: lam_wiki.py ENTRADA SALIDA
import struct,sys
f=open(sys.argv[1],'rb'); _,n,_,_=struct.unpack('<4sIII',f.read(16)); I=[f.read(8) for _ in range(n)]; o=struct.pack('<I',n)+b''.join(b'\0\0\0\0'+i[4:] for i in I)
for i in I: f.seek(struct.unpack('<I',i[:4])[0]); o+=f.read(67072)
open(sys.argv[2],'wb').write(o); print(n,len(o))
