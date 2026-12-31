# datos.z: 8 x (largo, comprimido) y los trozos en deflate. El ingles va como XOR del espanol (casi todo es igual). guion.bin sale de guion.c; abajo_*4.bin de saltos.py; P4.cia es el icono (raiz del repo)
import zlib,struct
c=t=b''; a=None
for i,n in enumerate(('es.3dsx','en.3dsx','abajo_es4.bin','abajo_en4.bin','lam_es.bin','lam_en.bin','guion.bin','P4.cia')):
    d=open(n,'rb').read(); e=d
    if i<6 and i&1: assert len(a)==len(d); e=(int.from_bytes(a,'little')^int.from_bytes(d,'little')).to_bytes(len(d),'little')
    a=d; k=zlib.compressobj(9,8,-15); z=k.compress(e)+k.flush(); c+=struct.pack('<II',len(d),len(z)); t+=z; print(n,len(z))
open('datos.z','wb').write(c+t); print(len(c+t))
