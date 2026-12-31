# menu.py : dibujos del menu de habilidades/objetos (panel amarillo, filas, iconos, letras). Todo es dibujo propio; letras Barlow y Alegreya Sans (OFL)
import sys,math,random,struct
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageChops,ImageFilter
from lamina import F,S,T,L,reduce,corta,empaca,lz4,capas,mezcla
AX,AY=256,256; SP=8   # panel: 256x256 puntos, 2 texeles por punto
def curva(p,cerr=False,n=14):   # Catmull-Rom por los puntos dados
    q=[]; m=len(p)
    for i in range(m if cerr else m-1):
        g=lambda k:p[k%m] if cerr else p[min(max(k,0),m-1)]
        a,b,c,d=g(i-1),g(i),g(i+1),g(i+2)
        for k in range(n):
            t=k/n; q.append(tuple(.5*(2*b[j]+(c[j]-a[j])*t+(2*a[j]-5*b[j]+4*c[j]-d[j])*t*t+(-a[j]+3*b[j]-3*c[j]+d[j])*t**3) for j in(0,1)))
    if not cerr: q.append(p[-1])
    return q
BORDE=[(200,-6),(203,8),(206,15),(209,24),(214,36),(219.4,50),(222.6,58),(224.2,66),(224.6,72),(223.6,79),(221.6,87),(218.6,99),(214.6,111),(210.4,121),(205.6,129.6),(201.6,137),(202.4,142.6),(208.4,148.8),(214.4,156),(218,165),(220.6,174),(222.6,184),(225.4,193),(231,202),(238,211),(245,220),(251,231),(254,246)]
def borde_x(y):
    q=curva(BORDE); 
    for a,b in zip(q,q[1:]):
        if a[1]<=y<=b[1]: return a[0]+(b[0]-a[0])*(y-a[1])/max(b[1]-a[1],1e-6)
    return 254
class Lienzo:
    def __init__(s,w,h,k): s.w,s.h,s.k=w,h,k; s.im=Image.new('RGBA',(w*k,h*k),(0,0,0,0))
    def grad(s,c0,c1,y0=0,y1=None):
        y1=y1 or s.h; g=Image.new('RGBA',(1,s.h*s.k))
        for y in range(s.h*s.k): t=min(max((y/s.k-y0)/(y1-y0),0),1); g.putpixel((0,y),mezcla(c0,c1,t))
        return g.resize((s.w*s.k,s.h*s.k))
    def poli(s,p,c,masc=None):
        m=Image.new('L',s.im.size,0); ImageDraw.Draw(m).polygon([(x*s.k,y*s.k) for x,y in p],fill=255)
        if masc: m=ImageChops.multiply(m,masc)
        if isinstance(c,tuple): c=Image.new('RGBA',s.im.size,c)
        c=c.copy(); c.putalpha(ImageChops.multiply(m,c.getchannel('A'))); s.im.alpha_composite(c)
def cq(a,c,b,n=12): return [((1-t)**2*a[0]+2*t*(1-t)*c[0]+t*t*b[0],(1-t)**2*a[1]+2*t*(1-t)*c[1]+t*t*b[1]) for t in (k/n for k in range(n+1))]
def picos(notas,puntas,comba=.16):   # orilla de mechones: de cada muesca sale una punta curva
    p=[]
    for k,(x,y) in enumerate(puntas):
        a,b=notas[k],notas[k+1]
        for u,v,s in ((a,(x,y),1),((x,y),b,-1)):
            dx,dy=v[0]-u[0],v[1]-u[1]; c=((u[0]+v[0])/2-dy*comba*s*(.7 if s>0 else 1.25),(u[1]+v[1])/2+dx*comba*s*(.7 if s>0 else 1.25)); p+=cq(u,c,v)
    return p
def hoja(x,y,ang,largo,ancho,dobla):   # pluma: hoja curva desde (x,y)
    a=math.radians(ang); e,d=[],[]; px,py=x,y; N=22
    for k in range(N+1):
        t=k/N; b=a+math.radians(dobla)*t; w=ancho*math.sin(math.pi*min(t*.86+.1,1)**.8)*(1 if t<.98 else 0)
        nx,ny=math.sin(b),math.cos(b); e.append((px+nx*w,py+ny*w)); d.append((px-nx*w*.55,py-ny*w*.55)); px+=math.cos(b)*largo/N; py-=math.sin(b)*largo/N
    return e+[(px,py)]+d[::-1]
def trazo(a,c,b,w,ini=.0,fin=.0,n=26,asim=.5):   # pincelada: curva a-c-b, ancho w en el medio, puntas afiladas (ini/fin: ancho relativo en los extremos)
    p=cq(a,c,b,n); e,d=[],[]
    for k,(x,y) in enumerate(p):
        t=k/n; u,v=p[min(k+1,n)],p[max(k-1,0)]; dx,dy=u[0]-v[0],u[1]-v[1]; m=math.hypot(dx,dy) or 1; g=w*max(math.sin(math.pi*t)**.75,ini*(1-t)**2,fin*t**2)
        e.append((x-dy/m*g*asim,y+dx/m*g*asim)); d.append((x+dy/m*g*(1-asim),y-dx/m*g*(1-asim)))
    return e+d[::-1]
def forma(*seg):   # tramos curvos unidos por esquinas
    p=[]
    for q in seg: p+=curva(q) if len(q)>2 else q
    return p
# colores planos que caben justos en 4 bits por canal
PAL_=(255,238,136,255); AMA=(255,255,17,255); AMB=(255,238,0,255); ORO=(255,204,0,255); NAR=(255,170,0,255); NAB=(255,187,0,255)
def panel():
    l=Lienzo(AX,240,SP); b=curva(BORDE); cont=[(-4,-6)]+b+[(-4,246)]
    m=Image.new('L',l.im.size,0); ImageDraw.Draw(m).polygon([(x*SP,y*SP) for x,y in cont],fill=255)
    l.poli(cont,PAL_,m); P=lambda p,c: l.poli(p,c,m)
    # mechones claros que nacen en el borde derecho
    nt=[(184,-8),(195,6),(191,18),(201,29),(196,41),(205,52),(199,62),(208,72),(202,83),(207,95),(199,106),(202,117),(190,128)]
    pt=[(166,14),(146,3),(172,36),(120,33),(178,54),(136,62),(182,72),(92,84),(184,92),(142,103),(172,113),(108,122)]
    P([(262,-8)]+picos(nt,pt)+[(262,134)],AMA)
    for a,c,b_,w in (((216,56),(188,60),(160,53),4),((217,82),(176,87),(120,76),5),((212,101),(182,108),(150,121),4),((206,22),(190,24),(172,18),3)): P(trazo(a,c,b_,w,.6),PAL_)
    # tela dorada que cruza el panel
    for a,c,b_,w in (((40,132),(120,112),(208,134),17),((44,146),(120,150),(206,140),19),((50,160),(110,172),(176,150),15),((52,150),(80,126),(150,121),9),((58,182),(100,190),(140,184),11),((60,214),(90,196),(122,190),8),((90,203),(120,214),(142,194),10)): P(trazo(a,c,b_,w,.5 if a[0]<70 else 0,.15),ORO)
    # pliegues que caen a la derecha
    for a,c,b_,w,i_ in (((204,136),(168,176),(150,250),22,.5),((214,150),(196,190),(184,250),10,.5),((178,150),(146,186),(128,206),11,.5),((223,180),(214,214),(204,250),8,0),((229,198),(233,226),(226,250),7,0)): P(trazo(a,c,b_,w,i_,.7),ORO)
    # huecos claros entre pliegues
    for a,c,b_,w in (((60,141),(110,126),(170,131),4),((112,146),(150,140),(188,145),4),((66,166),(120,158),(172,155),3.4),((190,158),(172,184),(166,222),5),((168,170),(152,196),(146,226),3.4),((120,166),(148,164),(164,158),3)): P(trazo(a,c,b_,w),PAL_)
    # filos amarillos
    for a,c,b_,w in (((58,118),(120,112),(204,131),3.4),((54,152),(120,164),(196,150),3.2),((64,176),(116,184),(160,166),2.6),((198,150),(176,186),(160,238),2.8),((210,164),(196,200),(192,244),2.4),((222,196),(222,216),(216,244),2.2),((60,190),(96,196),(134,190),2.2),((72,128),(110,120),(150,126),2.4),((140,200),(118,222),(92,236),2.4)): P(trazo(a,c,b_,w),AMA)
    for a,c,b_,w in (((184,152),(166,176),(154,206),2.2),((214,176),(206,204),(204,236),2)): P(trazo(a,c,b_,w),AMB)
    # figura naranja: ala alzada, torso y manto (dibujo propio)
    for tx_,ty,w in ((88,66,7.5),(93,77,7.5),(91,88,7),(85,98,6.6),(76,108,6)): P(trazo((36,122),((36+tx_)/2-2,(122+ty)/2-7),(tx_,ty),w*1.7,.7),NAB)
    for tx_,ty,w in ((78,72,7),(82,83,7),(78,94,6.6),(70,104,6)): P(trazo((34,122),((34+tx_)/2-3,(122+ty)/2-6),(tx_,ty),w*1.7,.8),NAR)
    P(forma([(-6,90),(6,94),(14,101),(19,110)],[(19,110),(13,109)],[(13,109),(15,116),(22,122)],[(22,122),(23,112),(28,107),(36,106),(43,110),(47,118)],[(47,118),(47,130),(44,141),(48,154),(56,172),(61,196),(64,222),(67,250)],[(67,250),(24,250)],[(24,250),(27,214),(27,186),(30,164),(30,150),(25,143)],[(25,143),(16,141),(6,134),(-6,130)]),NAR)
    P(forma([(29,107),(27,101),(28,95),(33,91.5),(39,93),(41.5,98),(40,104),(37,108)],[(37,108),(29,107)]),NAR)
    for a,c,b_,w in (((38,95),(22,88),(8,72),8),((38,97),(24,94),(6,86),7),((36,93),(30,84),(20,66),6.4)): P(trazo(a,c,b_,w,.7),NAR)
    for a,c,b_,w in (((44,158),(50,196),(48,246),3.4),((34,176),(33,210),(34,246),2.6),((-4,106),(8,112),(14,124),3)): P(trazo(a,c,b_,w),NAB)
    # la palabra gigante no va aqui: es otra pieza
    l.im.putalpha(m); return l.im
NG=(24,23,22,255); BL=(255,255,255,255); VE=(154,246,0,255); GR=(66,66,70,255)
BARL=F+'barlow_Barlow-'; ALE=F+'alegreyasans_AlegreyaSans-Bold.ttf'
def tx(l,x,y,t,alto,c,borde=0,cb=NG,fuente='barlow_Barlow-ExtraBoldItalic.ttf',ang=0,esp=.2,cen=False,ancho=1.):   # texto con base en y
    ms=capas(t,alto,ang,[0]+([borde] if borde else []),esp,fuente)
    for m,co in zip(ms[::-1],([cb] if borde else [])+[c]):
        if ancho!=1.: m=m.resize((int(m.width*ancho),m.height),Image.LANCZOS)
        q=Image.new('L',l.im.size,0); q.paste(m,(int(x*S-(m.width/2 if cen else 6*S*ancho)),int(y*S-(m.height/2 if cen else (alto+6)*S)))); l.pon(q,co)
    return (ms[0].width/S-12)*ancho
def lz(w,h): return L(w,h)
def sello(t):   # !WEAK
    l=L(44,24); r=random.Random(7); cx,cy=22,12; p=[]; n=22
    for k in range(n*2):
        a=math.pi*k/n; e=1 if k%2==0 else .74+.08*r.random(); p.append((cx+math.cos(a)*(19.5 if k%2==0 else 17)*e*(1.06 if abs(math.cos(a))>.9 else 1),cy+math.sin(a)*(10.2 if k%2==0 else 9)*e))
    l.poli(p,(140,0,8,255)); l.poli([(cx+(x-cx)*.93,cy+(y-cy)*.88) for x,y in p],(236,22,34,255))
    tx(l,22.4,12.2,t,6.6 if len(t)<6 else 5.6,BL,.75,(110,0,6,255),ang=-6,cen=True); return l.im
def chapa(t):   # L / R blancas con esquina cortada
    l=L(24,14); p=[(3,2.5),(21,2.5),(21,11.5),(9,11.5),(5,8.6)]
    if t=='R': p=[(24-x,y) for x,y in p]
    l.poli([(x+(1 if t=='L' else -1)*0,y) for x,y in p],BL); tx(l,13 if t=='L' else 11,7,t,5.6,(40,36,34,255),fuente='barlow_Barlow-ExtraBold.ttf',cen=True); return l.im
def flecha(d):   # galones rojos con brillo
    l=L(28,30); g=Image.new('L',l.im.size,0); w=Image.new('L',l.im.size,0)
    for dx in (0,5.2):
        p=[(16+dx,6),(8.6+dx,15),(16+dx,24),(16+dx,19.4),(12.6+dx,15),(16+dx,10.6)]
        if d>0: p=[(28-x,y) for x,y in p]
        ImageDraw.Draw(w).polygon([(x*S,y*S) for x,y in p],fill=255)
    b=w.filter(ImageFilter.GaussianBlur(3.2*S)).point(lambda v:min(255,int(v*2.1))); l.pon(b,(255,30,10,255)); b=w.filter(ImageFilter.MaxFilter(17)).filter(ImageFilter.GaussianBlur(.5*S)); l.pon(b,(230,20,10,255)); l.pon(w,BL); return l.im
def carta():
    l=L(26,30); import math as M
    a=M.radians(-10); q=lambda x,y:(13+x*M.cos(a)-y*M.sin(a),16+x*M.sin(a)+y*M.cos(a)); re=lambda u,v:[q(-u,-v),q(u,-v),q(u,v),q(-u,v)]
    l.poli(re(7.2,10.2),(16,60,150,255)); l.poli(re(6.4,9.4),(60,170,255,255)); l.poli(re(5.2,8.2),(24,104,214,255)); l.poli(re(4.6,7.6),(70,176,255,255))
    x,y=q(0,0); l.circ(x,y,3.4,(24,104,214,255)); l.circ(x,y,2.5,(150,220,255,255)); l.poli([q(0,-5.6),q(1.2,0),q(0,5.6),q(-1.2,0)],(200,238,255,255))
    for (x,y,r) in ((7.2,6.4,5.6),): l.poli([(x,y-r),(x+r*.2,y-r*.2),(x+r,y),(x+r*.2,y+r*.2),(x,y+r),(x-r*.2,y+r*.2),(x-r,y),(x-r*.2,y-r*.2)],BL)
    return l.im
def placa():   # fondo negro del icono
    l=L(34,16); f=lambda e:[(8-e*.2,2.4-e),(31+e,2.4-e),(27.6+e,13.4+e),(8-e*.2,13.4+e)]
    l.circ(8.5,7.9,6.2,(96,92,70,255)); l.poli(f(.7),(96,92,70,255)); l.circ(8.5,7.9,5.5,(16,16,18,255)); l.poli(f(0),(16,16,18,255)); return l.im
def estrella(l,x,y,r,c,e=.2,n=4,g=0): l.poli([(x+math.cos(g+math.pi*k/n)*(r if k%2==0 else r*e),y+math.sin(g+math.pi*k/n)*(r if k%2==0 else r*e)) for k in range(2*n)],c)
def icono(k):   # 0 fisico 1 fuego 2 hielo 3 rayo 4 viento 5 luz 6 oscuridad 7 todopoderoso 8 estado 9 curacion 10 apoyo 11 pasiva
    l=L(24,14); x,y=12,7
    if k==0:
        c=(255,140,40,255); l.poli([(4,10.5),(12,5.4),(20,2.4),(14,7.6),(6,11.8)],c); l.poli([(7,2.6),(11.4,5.2),(9.6,6.4)],c); l.poli([(13,8.6),(18.6,11.6),(11.6,10)],c); estrella(l,12.4,6.6,3.4,(255,214,120,255),.34)
    elif k==1:
        l.poli(curva([(12,12.6),(7.4,11),(6.6,7.6),(9.4,4.2),(9.8,6.4),(12,1.2),(13.6,5),(15.2,3.8),(17.6,8),(16.2,11.4)],True),(255,76,18,255)); l.poli(curva([(12,12.2),(9.8,10.6),(10.4,8),(12.4,5.6),(14,8.4),(14,11)],True),(255,206,40,255))
    elif k==2:
        c=(120,220,255,255)
        for i in range(3):
            a=math.pi*i/3+.52; dx,dy=math.cos(a)*6,math.sin(a)*6; nx,ny=-math.sin(a)*.75,math.cos(a)*.75; l.poli([(x-dx+nx,y-dy+ny),(x+dx+nx,y+dy+ny),(x+dx-nx,y+dy-ny),(x-dx-nx,y-dy-ny)],c)
        estrella(l,x,y,3.6,(224,248,255,255),.6,6,.52)
    elif k==3: l.poli([(14.6,1),(6.4,7.8),(11,7.6),(8.4,13.2),(17.8,5.8),(12.8,6)],(255,232,30,255))
    elif k==4:
        c=(66,232,74,255); l.poli(curva([(3.4,9.4),(4.4,5),(8,3.4),(7,5.6),(8.2,7.2),(13,6.6),(20.6,2.2),(17.4,8.2),(11,11.6),(6,11.8)],True),c); l.poli(cq((8.6,9.6),(13,9.4),(17.4,5.4))+cq((17.4,5.4),(13,8.2),(8.6,8.6)),(16,16,18,255))
    elif k==5:
        c=(255,252,226,255); l.circ(x,y,5.8,c); l.circ(x,y,4.4,(16,16,18,255)); estrella(l,x,y,7.4,c,.24,4,.6); l.circ(x,y,1.7,c)
    elif k==6:
        c=(186,70,240,255); l.poli(curva([(4,7),(8,3.2),(12,2.4),(16,3.2),(20,7),(16,10.8),(12,11.6),(8,10.8)],True),c); l.circ(x,y,3.3,(16,16,18,255)); l.poli([(12,3.8),(13.4,7),(12,10.2),(10.6,7)],(236,170,255,255))
    elif k==7: estrella(l,x,y,6.6,(255,255,255,255),.36,8); l.circ(x,y,2.2,(120,200,255,255))
    elif k==8:
        c=(255,70,190,255); p=[]
        for i in range(60): a=i*.19; r=.5+a*.5; p.append((x+math.cos(a)*r*1.15,y+math.sin(a)*r*.86))
        for (ax,ay),(bx,by) in zip(p,p[1:]): l.circ(ax,ay,.72,c)
    elif k==9:
        c=(40,240,170,255); estrella(l,12.4,7,6,c,.2); estrella(l,5.4,8.8,3,c,.24); estrella(l,18.8,4.2,3.2,c,.24)
    elif k==10:
        c=(84,120,255,255); q=lambda u,v:(3.6+u*2.5+v*-.5+1.4,2.6+v*2.9+math.sin(u*.9)*.9)
        for u in range(6):
            for v in range(3):
                if (u+v)%2==0: l.poli([q(u,v),q(u+1,v),q(u+1,v+1),q(u,v+1)],c)
                else: l.poli([q(u,v),q(u+1,v),q(u+1,v+1),q(u,v+1)],(30,40,96,255))
    else:
        c=(200,204,214,255); l.poli([(12,2),(17,7.4),(13.8,7.4),(13.8,12),(10.2,12),(10.2,7.4),(7,7.4)],c)
    return l.im
def pildora():
    l=L(34,16); l.pastilla(3,2.4,31,13.6,5.6,BL); return l.im
def fila():   # barra de la fila elegida: verde arriba, roja abajo
    l=L(176,24); l.pastilla(4,2.6,172,20.2,8.4,(48,236,40,255)); m=l.masc(lambda d:d.rounded_rectangle([4.4*S,4.2*S,172*S,21.4*S],8.6*S,fill=255)); q=l.masc(lambda d:d.rectangle([0,12*S,176*S,24*S],fill=255)); l.pon(ImageChops.multiply(m,q),(236,20,24,255)); l.pastilla(5.2,4.1,170.4,19.6,7.6,(42,43,48,255)); return l.im
def rotulo(t,alto,c,b,cb,f='barlow_Barlow-ExtraBoldItalic.ttf',w=120,h=24,esp=.2,ancho=1.): l=L(w,h); tx(l,5,h/2+alto/2,t,alto,c,b,cb,f,0,esp,False,ancho); return l.im
def pregunta(t):
    l=L(190,20); ms=capas(t,7.0,0,[0],.2,'barlow_Barlow-BoldItalic.ttf')[0].getbbox(); w=(ms[2]-ms[0])/S; l.pastilla(1,2,w+22,18,7,(34,30,20,214)); estrella(l,8.4,10,4.6,(214,176,60,255),.26); tx(l,14.4,13.4,t,7.0,BL,.9,(40,36,24,255),'barlow_Barlow-BoldItalic.ttf'); return l.im
def botoncito(b,t):
    l=L(100,18); l.circ(9.5,9,6.6,BL); l.circ(9.5,9,5.5,(38,35,30,255)); tx(l,9.5,9,b,5.9,BL,fuente='barlow_Barlow-ExtraBold.ttf',cen=True); tx(l,18,12.2,t,6.5,BL,.95,(44,38,24,255),'barlow_Barlow-BoldItalic.ttf'); return l.im
ROJ=(248,12,52,255)
def rombo():   # marca del enemigo elegido
    l=L(64,60); x,y=32,30; d=lambda a,b,ox=0,oy=0:[(x+ox,y-b+oy),(x+a+ox,y+oy),(x+ox,y+b+oy),(x-a+ox,y+oy)]
    l.poli(d(25.6,24.6),(228,16,56,190)); l.poli(d(24.2,23.2),(6,4,14,150))
    for sx in (-1,1):
        for sy in (-1,1):   # lineas que se pasan en las esquinas de arriba y de abajo
            if sy>0 and sx<0: continue
            u,v=(sx*13.2,sy*12.6); l.poli([(x+u-5.4*sx-.5,y+v+5.2*sy*-1-.5),(x+u-5.4*sx+.5,y+v-5.2*sy+.5),(x+u+6*sx+.5,y+v+5.8*sy+.5),(x+u+6*sx-.5,y+v+5.8*sy-.5)],(228,16,56,150))
    l.poli(d(20.4,20.2,.5),ROJ); l.poli(d(17.2,17.6,-1.3),(8,5,12,255)); l.poli(d(16.4,16.8,-1.3),(66,40,14,255)); l.poli([(x-1.3,y-16.8),(x+15.1,y),(x-1.3,y+5),(x-17.7,y)],(82,50,18,255)); return l.im
def cartel():   # placa inclinada del nombre
    l=L(134,40); m=Image.new('L',l.im.size,0); d=ImageDraw.Draw(m); S_=S
    def pil(x0,y0,x1,y1,r): q=Image.new('L',l.im.size,0); ImageDraw.Draw(q).rounded_rectangle([x0*S_,y0*S_,x1*S_,y1*S_],r*S_,fill=255); return q
    R_=pil(8.2,13.2,124,31.4,8.8); ImageDraw.Draw(R_).polygon([(118*S_,31.2*S_),(127.4*S_,31.2*S_),(129.4*S_,35.6*S_)],fill=255); ImageDraw.Draw(R_).rectangle([116*S_,22*S_,126*S_,31.3*S_],fill=255)
    K_=pil(9.6,11.4,140,28.8,8.4)
    for q,c_ in ((R_,ROJ),(K_,(46,43,43,255))): l.pon(q.rotate(7.0,Image.BICUBIC,center=(67*S_,20*S_)),c_)
    return l.im
def estado(t): l=L(36,18); tx(l,18,9,t,7.0,BL,1.25,(236,14,44,255),'barlow_Barlow-ExtraBoldItalic.ttf',ang=-6.5,cen=True,esp=.3); return l.im
def punta(a):   # sube / baja
    l=L(14,14); p=[(7,1.8),(12,7.4),(9,7.4),(9,12),(5,12),(5,7.4),(2,7.4)]; p=p if a else [(x,14-y) for x,y in p]
    c_=(255,228,30,255) if a else (96,190,255,255); q=[(7+(x-7)*1.28,7+(y-7)*1.2) for x,y in p]; l.poli(q,(24,14,10,255)); l.poli([(7+(x-7)*.92,7+(y-7)*.92) for x,y in p],c_); return l.im
TXT={'en':dict(e=('ATK','DEF','AGI'),q='Which skill do you want to use?',qi='Which item do you want to use?',qp='Which Persona do you want?',a='Confirm',b='Back',w='!WEAK',info='INFO'),
     'es':dict(e=('ATQ','DEF','AGI'),q='¿Qué habilidad quieres usar?',qi='¿Qué objeto quieres usar?',qp='¿Qué Persona quieres?',a='Aceptar',b='Volver',w='DÉBIL',info='INFO')}
def sprites(i):
    t=TXT[i]; o=(0,0); d={'fila':(fila(),(88,12)),'placa':(placa(),(17,8)),'pild':(pildora(),(17,8)),'sello':(sello(t['w']),(22,12)),'L':(chapa('L'),(12,7)),'R':(chapa('R'),(12,7)),'fi':(flecha(-1),(14,15)),'fd':(flecha(1),(14,15)),'carta':(carta(),(13,15))}
    for k in range(12): d[f'i{k}']=(icono(k),(12,7))
    d['SP']=(rotulo('SP',4.6,(196,255,40,255),.95,(20,44,10,255),w=22,h=14),(5,7)); d['HP']=(rotulo('HP',4.6,(255,190,90,255),.95,(70,16,4,255),w=22,h=14),(5,7))
    d['info']=(rotulo(t['info'],10.6,(244,255,24,255),0,NG,'barlow_Barlow-ExtraBold.ttf',w=70,h=24,esp=.4),(5,12)); d['q']=(pregunta(t['q']),(0,10)); d['qi']=(pregunta(t['qi']),(0,10)); d['a']=(botoncito('A',t['a']),(0,9)); d['b']=(botoncito('B',t['b']),(0,9))
    d['rombo']=(rombo(),(32,30)); d['cartel']=(cartel(),(67,20)); d['sube']=(punta(1),(7,7)); d['baja']=(punta(0),(7,7))
    for k in range(3): d[f'e{k}']=(estado(t['e'][k]),(18,9))
    return {k:corta(a,c) for k,(a,c) in d.items()}
CAR=''.join(chr(c) for c in range(33,127))+'áéíóúñüÁÉÍÓÚÑÜ¿¡’'   # los acentos van en el orden de los codigos 80DF.. del juego
NUM=''.join(chr(0xe000+k) for k in range(10))   # cifras de los costos
EM=12.0   # alto del renglon en puntos
def glifos(fuente=ALE,em=EM):
    k=S; f=ImageFont.truetype(fuente,int(em*k)); g={}; asc=10*k
    fn=ImageFont.truetype(F+'barlow_Barlow-Bold.ttf',int(8.4*k/.7)); fl=ImageFont.truetype(F+'barlow_Barlow-Bold.ttf',int(7.5*k/.7))
    for c in CAR+NUM:
        u=f; t=c
        if c in NUM: u=fn; t=chr(48+NUM.index(c))
        elif c.isdigit(): u=fl   # cifras de altura pareja
        w=u.getlength(t); m=Image.new('RGBA',(int(w)+6*k,16*k),(255,255,255,0)); q=Image.new('L',m.size,0); ImageDraw.Draw(q).text((3*k,asc),t,font=u,fill=255,anchor='ls'); m.putalpha(q)
        a,(cx,cy)=corta(m,(3,10)); g[c]=(a,(cx,cy),w/k)
    g[' ']=(None,(0,0),f.getlength(' ')/k); return g
def letrona(c,alto=39,sesgo=.10,ancho=1.0):   # letras grandes de fondo: solo mascara
    f=ImageFont.truetype(F+'barlow_Barlow-ExtraBold.ttf',int(alto*8/.7)); w=f.getlength(c); m=Image.new('L',(int(w)+20*8,int(alto*8*1.5)),0); ImageDraw.Draw(m).text((10*8,alto*8*1.3),c,font=f,fill=255,anchor='ls')
    m=m.transform(m.size,Image.AFFINE,(1,sesgo,-sesgo*alto*8*1.3,0,1,0),Image.BICUBIC); return m,w/8
# ---- maqueta: los mismos numeros que usa h.c
class Hoja:
    def __init__(s,sx,sy): s.sx,s.sy=sx,sy; s.im=Image.new('RGBA',(int(400*sx),int(240*sy)),(0,0,0,255))
    def pon(s,a,cx,cy,col=(1,1,1),al=1.,ex=1.,ey=1.,g=0.):   # a: texeles (2 por punto)
        im=Image.fromarray(a,'RGBA') if not isinstance(a,Image.Image) else a; h,w=im.height/2*ey,im.width/2*ex
        c,n=math.cos(g),math.sin(g); W,H=s.im.size
        # inversa: pixel de pantalla -> texel
        A=(c/s.sx,n/s.sy); B=(-n/s.sx,c/s.sy); x0=-cx*c-cy*n; y0=cx*n-cy*c
        T_=(A[0]*2/ex,A[1]*2/ex,(x0+w/2)*2/ex,B[0]*2/ey,B[1]*2/ey,(y0+h/2)*2/ey)
        im=Image.merge('RGBA',[ch.point(lambda v,k=k:int(v*k)) for ch,k in zip(im.split(),(*col,al))]); big=im.transform((W*2,H*2),Image.AFFINE,(T_[0]/2,T_[1]/2,T_[2],T_[3]/2,T_[4]/2,T_[5]),Image.BILINEAR).resize((W,H),Image.BOX); s.im.alpha_composite(big)
    def poli(s,p,c):
        m=Image.new('L',(s.im.width*4,s.im.height*4),0); ImageDraw.Draw(m).polygon([(x*s.sx*4,y*s.sy*4) for x,y in p],fill=255); m=m.resize(s.im.size,Image.BOX); q=Image.new('RGBA',s.im.size,c[:3]+(255,)); q.putalpha(m.point(lambda v:v*c[3]//255)); s.im.alpha_composite(q)
def maqueta(i,fondo,sx,sy,filas,per,info,sel=0):
    h=Hoja(sx,sy); h.im.paste(fondo.resize(h.im.size,Image.LANCZOS)); ps=sprites(i); g=glifos()
    def letra(x,y,t,c,al=1.,e=1.,ang=0.):
        cs,sn=math.cos(ang),math.sin(ang); u=0
        for ch in t:
            a,(cx,cy),w=g.get(ch,g['?'])
            if a is not None: X=(u+cx)*e; Y=cy*e; h.pon(a,x+X*cs-Y*sn,y+X*sn+Y*cs,c,al,e,e,ang)
            u+=w
        return u*e
    def sp(k,x,y,**k2): a,(cx,cy)=ps[k]; ex,ey=k2.get('ex',1.),k2.get('ey',1.); h.pon(a,x+cx*ex,y+cy*ey,**k2)
    n=lambda *v:tuple(q/255 for q in v)
    h.poli([(0,0),(400,0),(400,240),(0,240)],(6,8,16,150))
    # panel INFO (va detras del amarillo)
    sp('info',232,104.5); h.poli([(200,107.6),(266,107.6),(200,113)],(244,255,8,255)); 
    h.poli([(196,115),(400,95),(400,140),(196,161)],(44,44,46,255)); h.poli([(286,152),(400,140.2),(400,152)],(248,255,6,255))
    fin=[letrona(c,46,.10) for c in 'PERSONA']; ang=-.075; ox,oy=7,62; pl=panel(); 
    def palabra(dentro):
        x=0
        for (m,w) in fin:
            a=Image.new('RGBA',m.size,(255,255,255,0)); a.putalpha(m); a=a.resize((m.width//4,m.height//4),Image.LANCZOS); cx=(x+w/2)*1.12; cy=-46*1.3+a.height/4; X=cx*math.cos(ang)-cy*math.sin(ang); Y=cx*math.sin(ang)+cy*math.cos(ang)
            h.pon(a,ox+X,oy+Y,n(255,180,24) if dentro else n(255,190,30),1. if dentro else .3,ex=1.12,g=ang); x+=w*.965
    palabra(False); q=Image.fromarray(np.asarray(pl.resize((512,480),Image.BOX))); h.pon(q,128,120)
    t=h.im.copy(); palabra(True); m=Image.new('L',t.size,0); bb=curva(BORDE); ImageDraw.Draw(m).polygon([(X*sx,Y*sy) for X,Y in [(-4,-6)]+bb+[(-4,246)]],fill=255); t.paste(h.im,(0,0),m); h.im=t
    # barra de arriba
    h.poli([(0,24),(190,24),(190,45),(0,45)],(40,28,8,222)); sp('fi',15,34.5,ex=.82,ey=.82); sp('L',34,34.5); w=sum(g.get(c,g['?'])[2] for c in per)*1.06; cx=98-(w+20)/2; sp('carta',cx+5,33.5,ex=.9,ey=.9); letra(cx+17,38.7,per,(1,1,1),1.,1.06); sp('R',156,34.5); sp('fd',175,34.5,ex=.82,ey=.82)
    for k,(ic,nom,cos,tipo,debil) in enumerate(filas):
        y=57+17*k; x=27+3*k
        if k==sel: sp('fila',101+3*k,y)
        sp('placa',x+15,y); sp(f'i{ic}',x+15.5,y); letra(x+34,y+3.9,nom,(1,1,1) if k==sel else n(38,32,16))
        sp('pild',x+131,y,col=n(154,246,0) if k==sel else n(66,66,70),ex=.98,ey=.92); s=''.join(NUM[int(q)] for q in str(cos)); w=sum(g[c][2] for c in s)*.98; letra(x+127-w/2,y+4.2,s,n(28,44,10) if k==sel else n(190,250,50),1.,.98); sp(tipo,x+134,y+2.6)
        if debil: sp('sello',x-8,y-3.4,ex=.8,ey=.8)
    for k,t_ in enumerate(info): letra(238-1.1*k,127+13*k-0,t_,n(232,244,110),1.,1.,-.098)
    sp('q',4,212); sp('a',6,228); sp('b',62 if i=='en' else 62,228); return h.im.convert('RGB')
# ---- texturas: 0 panel (2x1 texeles por punto, RGBA4), 1 dibujos (2x2, RGBA4), 2 letras (LA4: palabra 2x1, letras 2x2)
ORDEN=['fila','placa','pild','sello','L','R','fi','fd','carta']+[f'i{k}' for k in range(12)]+['SP','HP','info','q','qi','a','b','rombo','cartel','e0','e1','e2','sube','baja','liso']
MOR=[sum(((x>>b)&1)<<(2*b)|((y>>b)&1)<<(2*b+1) for b in range(3)) for y in range(8) for x in range(8)]
def cuatro(a): return ((a.astype(np.uint16)*15+127)//255).astype(np.uint16)
def teja(v):   # v: matriz de valores (h,w) -> orden 8x8 de la 3DS
    h,w=v.shape; r=np.zeros(w*h,v.dtype)
    for k in range(64): y,x=divmod(k,8); r.reshape(h//8,w//8,64)[:,:,MOR[k]]=v[y::8,x::8]
    return r
def rgba4(o): q=cuatro(o); return teja((q[...,0]<<12)|(q[...,1]<<8)|(q[...,2]<<4)|q[...,3]).astype('<u2').tobytes()
def la4(o): q=cuatro(o); return teja((q[...,0]<<4)|q[...,3]).astype('u1').tobytes()
def reduce2(im,px,py):   # como reduce() pero con paso distinto en cada eje
    a=np.asarray(im,dtype=np.float32); h,w=a.shape[0]//py,a.shape[1]//px; a=a[:h*py,:w*px].reshape(h,py,w,px,4); al=a[...,3:4]/255; s_=al.sum((1,3)); c_=(a[...,:3]*al).sum((1,3))/np.maximum(s_,1e-6); A=s_/(px*py)*255; hay=(s_>1e-3)[...,0]
    for _ in range(3):
        n=np.zeros_like(c_); k=np.zeros(hay.shape+(1,),np.float32)
        for dy in(-1,0,1):
            for dx in(-1,0,1): v=np.roll(hay,(dy,dx),(0,1))[...,None]; n+=np.roll(c_,(dy,dx),(0,1))*v; k+=v
        nue=(~hay)&(k[...,0]>0); c_[nue]=(n/np.maximum(k,1))[nue]; hay|=nue
    return np.clip(np.concatenate([c_,A],-1)+.5,0,255).astype(np.uint8)
def palabra(t,alto=46,x0=7,base=62,ancho=1.12,ang=-.075,fuera=.3,x1=262):   # palabra gigante de fondo ya girada; fuera del panel queda a media luz
    k=8; W_,H_=x1,62; im=Image.new('L',(W_*k,H_*k),0); xs=0; f=ImageFont.truetype(F+'barlow_Barlow-ExtraBold.ttf',int(alto*k/.7)); an=sum(f.getlength(c) for c in t)/k*.965*ancho
    if x0+an>x1-4: ancho*=(x1-4-x0)/an
    q=Image.new('L',(W_*k*2,int(alto*k*2)),0); d=ImageDraw.Draw(q); x=0.
    for c in t: d.text((x+20*k,alto*k*1.4),c,font=f,fill=255,anchor='ls'); x+=f.getlength(c)*.965
    # destino (pt) -> origen: deshace giro, ancho y sesgo
    c_,s_=math.cos(ang),math.sin(ang); se=.10
    # u=((X-x0)c+(Y-base)s), v=(-(X-x0)s+(Y-base)c) ; letra: x=u/ancho+se*v , y=v
    a0=(c_/ancho+se*-s_); a1=(s_/ancho+se*c_); b0=-s_; b1=c_
    im=q.transform(im.size,Image.AFFINE,(a0,a1,(20+(-x0*a0-base*a1))*k,b0,b1,(alto*1.4+(-x0*b0-base*b1))*k),Image.BICUBIC)
    m=Image.new('L',im.size,int(255*fuera)); ImageDraw.Draw(m).polygon([(X*k,Y*k) for X,Y in [(-4,-6)]+curva(BORDE)+[(-4,246)]],fill=255); im=ImageChops.multiply(im,m)
    o=Image.new('RGBA',im.size,(255,255,255,0)); o.putalpha(im); b=im.getbbox(); xa,ya=b[0]//4,b[1]//8; xb,yb=-(-b[2]//4),-(-b[3]//8); xb+=(xb-xa)&1; a=reduce2(o.crop((xa*4,ya*8,xb*4,yb*8)),4,8); a[...,:3]=255
    return a,((xa+xb)/4,(ya+yb)/2)
ARO=[(-6,60),(-2,120),(1.5,165),(4.2,189),(9.3,211),(14,224),(24,233.5),(48,239.5),(100,243.5),(160,242.5),(229,237),(292,229.8),(333,223.5),(375,216.7),(389,213),(395,207),(399.4,189),(401.5,150),(400,111),(396.5,66.7),(392,34),(386,16),(372,6),(340,0),(280,-5),(200,-7),(100,-4.5),(50,-.5),(20.8,3.3),(7,9),(0,18),(-5,34)]
def marco():   # marco amarillo inclinado con filo rojo y verde; 1 texel por punto
    k=8; q=curva(ARO,True,10); n=len(q); im=Image.new('RGBA',(400*k,240*k),(238,238,0,255)); d=ImageDraw.Draw(im)
    def corre(e):   # contorno movido e puntos hacia adentro
        r=[]
        for i in range(n):
            a,b=q[i-3],q[(i+3)%n]; dx,dy=b[0]-a[0],b[1]-a[1]; m=math.hypot(dx,dy); r.append(((q[i][0]+dy/m*e+0)*k,(q[i][1]-dx/m*e)*k))
        return r
    for e,co in ((-1.6,(221,17,51,255)),(1.5,(238,238,0,255)),(2.2,(170,221,17,255)),(5.4,(170,221,17,0))): d.polygon(corre(e),fill=co)
    return reduce2(im,k,k)
GRITO={'en':['WEAK!','CRITICAL!'],'es':['¡DÉBIL!','¡CRÍTICO!']}
def grito(t,w,h,izq,c1,c2):   # palabra en bloque que crece hacia la derecha, partida en dos colores; 2 texeles por punto
    k=8; f=ImageFont.truetype(BARL+'ExtraBoldItalic.ttf',900); b=f.getbbox(t); m=Image.new('L',(b[2]-b[0]+80,b[3]-b[1]+80),0)
    d=ImageDraw.Draw(m); d.text((40-b[0],40-b[1]),t,font=f,fill=255,stroke_width=26,stroke_fill=255); m=m.crop(m.getbbox()); W,H=w*k,h*k; e=5*k
    # cada columna se estira segun su lugar: a la izquierda baja y corta, a la derecha alta
    o=Image.new('L',(W,H),0); a=np.asarray(m.resize((W-2*e,H*2),Image.LANCZOS)); r=np.zeros((H,W),np.uint8); n=W-2*e
    for x in range(n):
        u=x/(n-1); y0=e+(H-2*e)*(1-izq)*.62*(1-u)**1.0; y1=H-e-(H-2*e)*.12*u; ys=np.arange(int(y0),int(y1)); r[ys,x+e]=a[np.clip(((ys-y0)/(y1-y0)*(2*H-1)).astype(int),0,2*H-1),x]
    o=Image.fromarray(r); g=o.filter(ImageFilter.MaxFilter(2*(e//2)+1)).filter(ImageFilter.GaussianBlur(k*.35)); im=Image.new('RGBA',(W,H),(0,0,0,0)); im.paste((20,12,8,255),(0,0),g)
    q=Image.new('RGBA',(W,H),c2+(255,)); dq=ImageDraw.Draw(q); dq.polygon([(0,0),(W*.74,0),(W*.60,H*.42),(W*.34,H*.78),(W*.14,H),(0,H)],fill=c1+(255,))
    dq.arc([W*.30,H*.18,W*.62,H*1.02],40,320,fill=(20,12,8,255),width=k); im.paste(q,(0,0),o); return reduce2(im,k,k),(0,0)
def cifron(c):   # cifra grande del dano: blanca con orilla naranja y filo oscuro
    k=8; w,h=26,34; f=ImageFont.truetype(BARL+'ExtraBoldItalic.ttf',26*k); im=Image.new('RGBA',(w*k,h*k),(0,0,0,0)); d=ImageDraw.Draw(im); av=f.getlength(c)/k
    for s_,co in ((4.2,(30,12,4,255)),(2.8,(255,140,24,255)),(0,(255,255,246,255))): d.text((w*k/2-av*k/2,4.5*k),c,font=f,fill=co,stroke_width=int(s_*k),stroke_fill=co)
    return reduce2(im,k,k),(0,0),av/2
TIRAS=[(0,0,400,30),(0,182,400,58),(0,30,18,152),(380,30,20,152)]   # pedazos del marco que tienen algo
PALABRA={'en':['PERSONA','ITEM'],'es':['PERSONA','OBJETO']}
def arma(i):
    pz=[]; tx=[]
    p=panel(); a=reduce2(p,4,8); o=np.zeros((256,512,4),np.uint8); o[:240]=a; o[240:]=a[239:240]; o[240:,:,3]=0; tx.append((512,256,4,o)); pz.append((0,0,512,240,128.,120.,0,1,0))
    ps=sprites(i); l=lz(6,6); l.poli([(-1,-1),(7,-1),(7,7),(-1,7)],BL); ps['liso']=(reduce(l.im,S//T),(0,0)); o,pos=empaca(ps,512,256); tx.append((512,256,4,o))
    for k in ORDEN: x,y,w,h=pos[k]; cx,cy=ps[k][1]; pz.append((x+3,y+3,w-6,h-6,0,0,1,2,0) if k=='liso' else (x,y,w,h,cx,cy,1,2,0))
    g=glifos(); d={}; y=1; o=np.zeros((256,512,4),np.uint8); o[...,:3]=255; pp=[]
    for t in PALABRA[i]: a,c=palabra(t); h,w=a.shape[:2]; o[y:y+h,1:1+w]=a; pp.append((1,y,w,h,*c,2,1,0)); y+=h+1
    e,pos=empaca({c:v[:2] for c,v in g.items() if v[0] is not None},512,256-y); o[y:]=e; o[y:][e[...,3]==0,:3]=255; tx.append((512,256,9,o)); pz+=pp
    o=np.zeros((256,512,4),np.uint8); o[:240,:400]=marco(); tx.append((512,256,4,o))
    assert not o[30:182,18:380,3].any(),'el marco se sale de las tiras'
    gr=[]; yy=33
    for t,(w,h,z,c1,c2) in zip(GRITO[i],((184,84,.62,(255,178,8),(255,240,64)),(214,60,.66,(238,24,40),(255,120,40)))): a,c0=grito(t,w,h,z,c1,c2); o[yy:yy+h,22:22+w]=a; gr.append((22,yy,w,h,0,0,3,2,0)); yy+=h+2
    for k in range(10): a,c0,av=cifron(str(k)); h,w=a.shape[:2]; x,yy=402+(k%4)*(w+1),2+(k//4)*(h+1); o[yy:yy+h,x:x+w]=a; gr.append((x,yy,w,h,0,0,3,2,round(av*8)))
    for x,yy,w,h in TIRAS: pz.append((x,yy,w,h,x+w/2-200,yy+h/2-120,3,0,0))
    pz+=gr
    for c in CAR+NUM: x,yy,w,h=pos[c]; a,(cx,cy),av=g[c]; pz.append((x,yy+y,w,h,cx,cy,2,2,round(av*8)))
    return tx,pz,round(g[' '][2]*8)
def graba(i):
    tx,pz,esp=arma(i); da=[]; cab=b''
    for w,h,f,o in tx: b=(rgba4 if f==4 else la4)(o); z=lz4(b); da.append(z+bytes(-len(z)%4)); cab+=struct.pack('<4HII',w,h,f,2 if f==4 else 1,len(z),0)
    b=struct.pack('<4s4H',b'PEL2',len(tx),len(pz),esp,0)+cab+b''.join(struct.pack('<4H2h4B',x,y,w,h,round(cx*8),round(cy*8),t,dy,av,0) for x,y,w,h,cx,cy,t,dy,av in pz)+b''.join(da)
    open(f'menu_{i}.lz','wb').write(b); print(i,[len(z) for z in da],'total',len(b),'piezas',len(pz))
    for k,(w,h,f,o) in enumerate(tx): q=Image.new('RGBA',(w,h),(90,90,96,255)); q.alpha_composite(Image.fromarray((cuatro(o)*17).astype(np.uint8),'RGBA')); q.convert('RGB').save(f'menu_{i}_{k}.png')
def nombres(): return 'enum{PAN,'+','.join('S_'+k for k in ORDEN)+',PAL0,PAL1,MAR,DEB=MAR+4,CRI,DIG,GLI=DIG+10};\n'
if __name__=='__main__':
    for i in sys.argv[1:] or ['en','es']: graba(i)
    open('menu_piezas.h','w').write('// hecho por menu.py: orden de las piezas de menu_*.lz\n'+nombres())
