# camgira.py ID PANT SALIDA pisos... : 4 fotos por piso andando contra paredes
import sys,time,subprocess as sp,os
from monton import *
from PIL import Image
I,P,O=sys.argv[1:4]; S='/ruta/al/proyecto/'; e=Emu(I); im=[]
def esp():
    t=time.time()
    while time.time()-t<8:
        f=e.u(0x762ea0)
        if e.u(f+0x94)==999: break
        time.sleep(.2)
    time.sleep(1.2)
for v in map(int,sys.argv[4:]):
    e.salta(3,v); time.sleep(1.5); esp()
    sp.run(['python3','foto.py',P,S+O+'_.png']+'aba:.9 espera:.3 foto izq:.6 espera:.3 foto aba:.8 espera:.2 foto der:.7 aba:.4 espera:.2 foto'.split(),env=dict(os.environ,PANT=P,COL='4'),stdout=sp.DEVNULL); im.append(Image.open(S+O+'_.png').convert('RGB'))
R=Image.new('RGB',(1608,244*len(im)))
for i,x in enumerate(im): R.paste(x,(0,244*i))
R.save(S+O+'.png')
