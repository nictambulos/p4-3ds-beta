# mando.py ACCION...: a b x y arriba.. (tecla:seg), espera=seg, foto
import sys,time,ctypes as c,subprocess as sp,re,os
S='/ruta/al/proyecto'
X=c.CDLL('libX11.so.6'); T=c.CDLL('libXtst.so.6'); X.XOpenDisplay.restype=c.c_void_p; X.XStringToKeysym.restype=c.c_ulong; d=c.c_void_p(X.XOpenDisplay(os.environ.get('PANT',':7').encode()))
os.environ['DISPLAY']=os.environ.get('PANT',':7'); SUF=os.environ.get('SUF','')
o=sp.run(['xwininfo','-root','-children'],capture_output=True,text=True).stdout; W=[int(m,16) for m in re.findall(r'(0x\w+) "Azahar \d',o)][0]
X.XMoveWindow(d,c.c_ulong(W),-100,-20); X.XRaiseWindow(d,c.c_ulong(W)); X.XSetInputFocus(d,c.c_ulong(W),1,0); X.XSync(d,0)
K=dict(mod='d',a='a',b='s',x='z',y='x',start='m',select='n',l='q',r='w',darr='t',daba='g',dizq='f',dder='h',arr='Up',aba='Down',izq='Left',der='Right')
def t(k,on): T.XTestFakeKeyEvent(d,X.XKeysymToKeycode(d,c.c_ulong(X.XStringToKeysym(K[k].encode()))),on,0); X.XFlush(d)
n=0; os.makedirs(S+'/dia',exist_ok=True); fs=[]
for q in sys.argv[1:]:
    k,_,s=q.partition(':'); s=float(s) if s else .12
    if k=='espera': time.sleep(s)
    elif k=='foto': f=f'{S}/dia/{SUF}f{n:02d}.png'; n+=1; fs.append(f); sp.run(f'xwd -root -silent | convert xwd:- -crop 400x490+0+0 +repage {f}',shell=True)
    else:
        for z in k.split('+'): t(z,1)
        time.sleep(s)
        for z in k.split('+'): t(z,0)
        time.sleep(.12)
if fs: sp.run(['montage']+fs+['-tile','5x','-geometry','+2+2',S+'/dia/'+SUF+'g.png'])
