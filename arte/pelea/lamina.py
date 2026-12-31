# lamina.py : arma la textura de la pelea (perilla, letreros, pistas) para la 3DS. Salida: pelea_<idioma>.lz + vista previa
# Letra: Barlow (licencia abierta OFL). Uso: PYTHONPATH=../pylib python3 lamina.py en es
import sys,math,struct
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageChops
S=16; T=2                      # muestras por punto, texeles por punto
F='../fuentes_libres/'; K=.148; AMAR=(255,242,0,255); OSC=(58,54,30,255); NEG=(36,34,32,255)
C=(64,56); W,H=160,116; R=182*K  # centro del aro dentro del lienzo, en puntos
def P(x,y): return (C[0]+(x-460)*K,C[1]+(y-487)*K)
PAL={'en':[('PERSONA',10.7,P(420,212),8.3,1),('ITEM',8.7,P(212,360),9.2,1),('SWITCH',7.6,P(815,448),7.2,1),('ATTACK',10.7,P(806,645),8.8,1),('GUARD',7.9,P(448,728),5,0)],
     'es':[('PERSONA',10.7,P(420,212),8.3,1),('OBJETO',8.0,P(196,358),9.2,1),('CAMBIAR',7.3,P(828,448),7.2,1),('ATAQUE',10.6,P(812,645),8.8,1),('DEFENSA',7.5,P(448,728),5,0)]}
PIS={'en':['ANALYSIS','TACTICS','ESCAPE','RUSH'],'es':['ANÁLISIS','TÁCTICAS','HUIR','AUTO']}; TEC=['L','<','SELECT','START']
BOT=[('X',402,296,5.5),('Y',246,456,5.5),('R',674,374,0),('A',674,534,5.5),('B',546,672,5.5)]
def mezcla(a,b,t): return tuple(int(round(a[i]+(b[i]-a[i])*t)) for i in range(len(a)))
class L:
    def __init__(s,w=W,h=H): s.W,s.H=w,h; s.im=Image.new('RGBA',(w*S,h*S),(0,0,0,0))
    def grad(s,ps):
        g=Image.new('RGBA',(1,s.H*S))
        for y in range(s.H*S):
            t=y/S; c=ps[0][1] if t<=ps[0][0] else ps[-1][1]
            for (t0,c0),(t1,c1) in zip(ps,ps[1:]):
                if t0<=t<=t1: c=mezcla(c0,c1,(t-t0)/(t1-t0)); break
            g.putpixel((0,y),c)
        return g.resize((s.W*S,s.H*S))
    def masc(s,f): m=Image.new('L',s.im.size,0); f(ImageDraw.Draw(m)); return m
    def pon(s,m,c):
        if isinstance(c,tuple): i=Image.new('RGBA',m.size,c[:3]+(255,)); a=m.point(lambda v:v*c[3]//255) if c[3]<255 else m
        else: i=c.copy(); a=ImageChops.multiply(m,c.getchannel('A'))
        i.putalpha(a); s.im.alpha_composite(i)
    def circ(s,cx,cy,r,c): s.pon(s.masc(lambda d:d.ellipse([(cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S],fill=255)),c)
    def poli(s,p,c): s.pon(s.masc(lambda d:d.polygon([(x*S,y*S) for x,y in p],fill=255)),c)
    def pastilla(s,x0,y0,x1,y1,r,c): s.pon(s.masc(lambda d:d.rounded_rectangle([x0*S,y0*S,x1*S,y1*S],r*S,fill=255)),c)
def capas(txt,alto,ang,bordes,esp=.3,fuente='barlow_Barlow-ExtraBoldItalic.ttf'):
    f=ImageFont.truetype(F+fuente,int(alto*S/.7)); w=sum(f.getlength(c)+esp*S for c in txt); mg=6*S; r=[]
    for b in bordes:
        m=Image.new('L',(int(w)+2*mg,int(alto*S)+2*mg),0); d=ImageDraw.Draw(m); x=mg
        for c in txt: d.text((x,mg+alto*S),c,font=f,fill=255,anchor='ls',stroke_width=int(b*S)); x+=f.getlength(c)+esp*S
        r.append(m.rotate(-ang,Image.BICUBIC,expand=True) if ang else m)
    return r
def letrero(txt,alto,cen,ang,halo,b1=.95,b2=1.75):
    l=L(); ms=capas(txt,alto,ang,[0,b1,b1+b2])
    for m,c in ((ms[2] if halo else None,AMAR),(ms[1],OSC),(ms[0],(255,255,255,255))):
        if m is None: continue
        t=Image.new('L',l.im.size,0); t.paste(m,(int(cen[0]*S-m.width/2),int(cen[1]*S-m.height/2))); l.pon(t,c)
    return l.im
def base():
    l=L(); cx,cy=C; dy=cy-1
    l.circ(cx,dy,45.2,l.grad([(dy-45,(255,242,60,96)),(dy-10,(255,238,20,118)),(dy+12,(255,234,0,172)),(dy+45,(255,228,0,230))]))
    l.circ(cx,cy,R,(17,16,8,255)); r=R-3.0
    l.circ(cx,cy,r,l.grad([(cy-r,(255,255,186,255)),(cy,(255,240,40,255)),(cy+r,(208,184,0,255))]))
    l.circ(cx,cy,r-1.15,l.grad([(cy-r,(255,250,110,255)),(cy-r*.3,(255,240,16,255)),(cy+r*.5,(248,224,0,255)),(cy+r,(255,240,30,255))]))
    for t,x,y,rb in BOT:
        x,y=P(x,y); g=math.atan2(y-cy,x-cx); l.poli([(cx+math.cos(g+s)*d,cy+math.sin(g+s)*d) for d,s in ((R-3.6,-.026),(R+1.0,-.02),(R+1.0,.02),(R-3.6,.026))],AMAR)
    return l.im
def mango():
    l=L(); cx,cy=C; r=R-3.0; a=math.radians(-27); ux,uy=math.cos(a),math.sin(a); nx,ny=-uy,ux; ri=r*.73; e=r*.92
    def q(u,n): return (cx+ux*u+nx*n,cy+uy*u+ny*n)
    def media(s,n0,rr,dn,c):
        p=[]
        for k in range(81):
            t=math.pi*k/80*s; u,v=rr*math.cos(t),rr*math.sin(t)+dn; v=min(v,n0) if s<0 else max(v,n0); p.append(q(u,v))
        l.poli(p,c)
    media(-1,-3.4,ri,0,(252,248,206,255)); media(-1,-3.4,ri*.93,2.4,l.grad([(cy-ri,(206,196,70,255)),(cy+4,(240,226,96,255))]))
    media(1,3.6,ri,0,l.grad([(cy-6,(112,100,0,255)),(cy+ri,(200,184,28,255))]))
    l.poli([q(-e,2.2),q(e,2.2),q(e*.94,4.4),q(-e*.94,4.4)],(180,160,0,255))
    l.poli([q(-e,-3.6),q(e,-3.6),q(e*1.03,-.6),q(e,2.4),q(-e,2.4),q(-e*1.03,-.6)],(255,234,0,255))
    l.poli([q(-e*.97,-3.6),q(e*.97,-3.6),q(e,-2.0),q(-e,-2.0)],(255,253,168,255))
    return l.im
def boton(k):
    t,x,y,rb=BOT[k]; x,y=P(x,y); l=L(); al=6.5 if rb else 5.2
    f=ImageFont.truetype(F+'barlow_Barlow-ExtraBold.ttf',int(al*S/.7)); m=Image.new('L',l.im.size,0); c=Image.new('L',(16*S,16*S),0); ImageDraw.Draw(c).text((8*S,8*S+al*S/2),t,font=f,fill=255,anchor='ms'); c=c.rotate(-7,Image.BICUBIC); m.paste(c,(int(x*S-8*S),int(y*S-8*S)))
    if rb: l.circ(x,y,rb,NEG)
    else: l.poli([(x-6.8,y-4.2),(x+7.8,y-3.6),(x+5.8,y+4.8),(x-6.0,y+3.8)],NEG)
    l.pon(m,(255,255,255,255)); return l.im
def pista(k,txt):  # tecla + palabra, para la linea de abajo
    l=L(110,20); t=TEC[k]; y=10; x=3
    if len(t)>1:
        m=capas(t,4.6,0,[0],.25,'barlow_Barlow-ExtraBold.ttf')[0]; b=m.getbbox(); w=(b[2]-b[0])/S+5.2; l.pastilla(x-.9,y-5.1,x+w+.9,y+5.1,5.1,(255,255,255,255)); l.pastilla(x,y-4.2,x+w,y+4.2,4.2,NEG); q=Image.new('L',l.im.size,0); q.paste(m.crop(b),(int((x+2.6)*S),int(y*S-(b[3]-b[1])/2))); l.pon(q,(255,255,255,255))
    else:
        w=9.2; l.pastilla(x-.9,y-5.1,x+w+.9,y+5.1,2.6,(255,255,255,255)); l.pastilla(x,y-4.2,x+w,y+4.2,1.8,NEG)
        if t=='<': l.poli([(x+6.2,y-3),(x+6.2,y+3),(x+2.4,y)],(255,255,255,255))
        else: m=capas(t,5.8,0,[0],0,'barlow_Barlow-ExtraBold.ttf')[0]; b=m.getbbox(); q=Image.new('L',l.im.size,0); q.paste(m.crop(b),(int((x+w/2)*S-(b[2]-b[0])/2),int(y*S-(b[3]-b[1])/2))); l.pon(q,(255,255,255,255))
    ms=capas(txt,6.6,0,[0,.95],.25,'barlow_Barlow-BoldItalic.ttf'); x+=w+2.4
    for m,c in ((ms[1],OSC),(ms[0],(255,255,255,255))): q=Image.new('L',l.im.size,0); q.paste(m,(int(x*S)-6*S,int((y+3.3)*S-6.6*S)-6*S)); l.pon(q,c)
    return l.im
def reduce(im,paso):   # promedio con alfa bien pesada; lo transparente hereda el color vecino para no dejar borde oscuro
    a=np.asarray(im,dtype=np.float32); h,w=a.shape[0]//paso,a.shape[1]//paso; a=a[:h*paso,:w*paso].reshape(h,paso,w,paso,4); al=a[...,3:4]/255
    s=al.sum((1,3)); c=(a[...,:3]*al).sum((1,3))/np.maximum(s,1e-6); A=s/(paso*paso)*255; hay=(s>1e-3)[...,0]
    for _ in range(3):
        n=np.zeros_like(c); k=np.zeros(hay.shape+(1,),np.float32)
        for dy in(-1,0,1):
            for dx in(-1,0,1): v=np.roll(hay,(dy,dx),(0,1))[...,None]; n+=np.roll(c,(dy,dx),(0,1))*v; k+=v
        nue=(~hay)&(k[...,0]>0); c[nue]=(n/np.maximum(k,1))[nue]; hay|=nue
    return np.clip(np.concatenate([c,A],-1)+.5,0,255).astype(np.uint8)
def corta(im,org):   # recorte alineado a texeles; devuelve texeles y centro respecto a org (en puntos)
    p=S//T; b=im.getbbox(); x0,y0=b[0]//p-1,b[1]//p-1; x1,y1=-(-b[2]//p)+1,-(-b[3]//p)+1
    x1+=(x1-x0)&1; y1+=(y1-y0)&1; x0,y0=max(x0,0),max(y0,0); r=reduce(im.crop((x0*p,y0*p,x1*p,y1*p)),p)
    return r,((x0+x1)/2/T-org[0],(y0+y1)/2/T-org[1])
def empaca(ps,w,h):   # acomoda por huecos libres (maxrects)
    o=np.zeros((h,w,4),np.uint8); pos={}; L_=[(1,1,w-1,h-1)]
    for k in sorted(ps,key=lambda k:-max(ps[k][0].shape[:2])*1000-min(ps[k][0].shape[:2])):
        a=ps[k][0]; hh,ww=a.shape[0]+1,a.shape[1]+1; m=None
        for x,y,W_,H_ in L_:
            if ww<=W_ and hh<=H_:
                c=(min(W_-ww,H_-hh),max(W_-ww,H_-hh)); 
                if m is None or c<m[0]: m=(c,x,y)
        assert m,('no cabe',k,ww,hh); _,x,y=m; o[y:y+hh-1,x:x+ww-1]=a; pos[k]=(x,y,ww-1,hh-1); n=[]
        for X,Y,W_,H_ in L_:
            if x>=X+W_ or x+ww<=X or y>=Y+H_ or y+hh<=Y: n.append((X,Y,W_,H_)); continue
            if x>X: n.append((X,Y,x-X,H_))
            if x+ww<X+W_: n.append((x+ww,Y,X+W_-x-ww,H_))
            if y>Y: n.append((X,Y,W_,y-Y))
            if y+hh<Y+H_: n.append((X,y+hh,W_,Y+H_-y-hh))
        L_=[r for q,r in enumerate(n) if not any((r!=t or q>u) and t[0]<=r[0] and t[1]<=r[1] and t[0]+t[2]>=r[0]+r[2] and t[1]+t[3]>=r[1]+r[3] for u,t in enumerate(n) if u!=q)]
    print('hueco mas grande libre',max(L_,key=lambda r:r[2]*r[3])); return o,pos
XB=[0,1,4,5,16,17,20,21]; YB=[0,2,8,10,32,34,40,42]
def baldosas(o):   # RGBA8 en el orden de la 3DS
    h,w=o.shape[:2]; v=(o[...,0].astype(np.uint32)<<24)|(o[...,1].astype(np.uint32)<<16)|(o[...,2].astype(np.uint32)<<8)|o[...,3]; r=np.zeros(w*h,np.uint32)
    for y in range(8):
        for x in range(8): r.reshape(h//8,w//8,64)[:,:,XB[x]+YB[y]]=v[y::8,x::8]
    return r.astype('<u4').tobytes()
def lz4(d):   # bloque LZ4 (lo abre un lector de 20 lineas en h.c)
    n=len(d); o=bytearray(); t={}; i=a=0
    def sec(li,off,ml):
        l=len(li); o.append((min(l,15)<<4)|(min(ml-4,15) if off else 0))
        if l>=15:
            l-=15
            while l>=255: o.append(255); l-=255
            o.append(l)
        o.extend(li)
        if off:
            o.extend(struct.pack('<H',off)); m=ml-4
            if m>=15:
                m-=15
                while m>=255: o.append(255); m-=255
                o.append(m)
    while i+4<=n-12:
        k=d[i:i+4]; j=t.get(k); t[k]=i
        if j is not None and i-j<65535:
            m=4
            while i+m+32<=n-5 and d[j+m:j+m+32]==d[i+m:i+m+32]: m+=32
            while i+m<n-5 and d[j+m]==d[i+m]: m+=1
            sec(d[a:i],i-j,m)
            for q in range(i+1,min(i+m,n-4),max(1,m//16)): t[d[q:q+4]]=q
            i+=m; a=i
        else: i+=1
    sec(d[a:],0,0); return bytes(o)
ORDEN=['base','mango','l0','l1','l2','l3','l4','b0','b1','b2','b3','b4','p0','p1','p2','p3']
def piezas(i):
    ps={'base':corta(base(),C),'mango':corta(mango(),C)}
    for k,t in enumerate(PAL[i]): ps[f'l{k}']=corta(letrero(*t),C)
    for k in range(5): ps[f'b{k}']=corta(boton(k),C)
    for k,t in enumerate(PIS[i]): ps[f'p{k}']=corta(pista(k,t),(0,10))
    return ps
def hace(i,w=512,h=256):
    ps=piezas(i); o,pos=empaca(ps,w,h); d=baldosas(o); z=lz4(d); cab=struct.pack('<4sHHII',b'PEL1',w,h,len(ORDEN),len(z))
    for k in ORDEN: x,y,ww,hh=pos[k]; cx,cy=ps[k][1]; cab+=struct.pack('<4H2h',x,y,ww,hh,round(cx*8),round(cy*8))
    open(f'pelea_{i}.lz','wb').write(cab+z); Image.fromarray(o,'RGBA').save(f'pelea_{i}.png'); print(i,'comprimido',len(z),{k:ps[k][1] for k in ('l0','l1','p0','p1','p2')}); return ps
if __name__=='__main__':
    for i in sys.argv[1:]: hace(i)
