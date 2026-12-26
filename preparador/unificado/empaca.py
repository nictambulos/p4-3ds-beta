# datos.z: programas, dibujos y textos de los dos idiomas, comprimidos (deflate): 6 x (largo, comprimido) y los trozos
import zlib,struct
c=t=b''
for n in('es.3dsx','en.3dsx','abajo_es3.bin','abajo_en3.bin','lam_es.bin','lam_en.bin'):
    d=open(n,'rb').read(); k=zlib.compressobj(9,8,-15); z=k.compress(d)+k.flush(); c+=struct.pack('<II',len(d),len(z)); t+=z
open('datos.z','wb').write(c+t); print(len(c+t))
