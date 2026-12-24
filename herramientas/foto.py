# foto.py PANT SALIDA paso ... : pasos de mando.py (a, b, arriba, espera:s ...) y "foto" guarda un cuadro ; hoja de 4 por fila
import sys,os,time,struct,subprocess as sp
PANT,SAL=sys.argv[1:3]; os.environ['DISPLAY']=PANT; W='/ruta/al/proyecto/work/'
from PIL import Image
def cap(h=240):
    d=sp.run(['xwd','-root','-silent'],capture_output=True).stdout; H=struct.unpack('>25I',d[:100]); o=H[0]+H[19]*12; bl=H[12]; k=H[11]//8; b=b''.join(d[o+y*bl:o+y*bl+400*k] for y in range(h)); return Image.frombuffer('RGB' if k==3 else 'RGBX',(400,h),b,'raw','BGR' if k==3 else 'BGRX',0,1).convert('RGB')
F=[]; H_=int(os.environ.get('ALTO','240')); C=int(os.environ.get('COL','4'))
for p in sys.argv[3:]:
    if p=='foto': F.append(cap(H_))
    elif p.startswith('espera:'): time.sleep(float(p[7:]))
    else: sp.run(['python3',W+'mando.py',p],env=dict(os.environ,PANT=PANT))
O=Image.new('RGB',(402*C,(len(F)+C-1)//C*(H_+2)))
for i,f in enumerate(F): O.paste(f,(i%C*402,i//C*(H_+2)))
O.save(SAL); print(len(F))
