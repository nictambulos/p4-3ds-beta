#!/usr/bin/env python3
"""haz_botones.py DATA.CVM BTL.CVM b.bin fuente.ttf [muestra.png]
Cambia en los dibujos del juego los botones de PS2 (circulo, equis, triangulo, cuadrado, L1, R1) por los de 3DS (B, A, X, Y, L, R).
b.bin solo lleva diferencias (nuevo XOR original) de los pixeles cambiados y una suma para reconocer cada dibujo: nada del juego."""
import mmap,struct,sys
from PIL import Image,ImageDraw,ImageFont
Q=8
# hoja: archivo, posicion; iconos: ('c',cx,cy,radio,letra,alto,fondo,giro)  disco | ('m',x0,y0,x1,y1,dx,borra_desde) quita el 1 y centra la letra | ('p',x0,y0,x1,y1,letra,alto) pastilla
H=[('D',0x6f3342f0,[('c',95.5,110.5,6.6,'B',11,'o',0),('c',119.5,110.5,6.6,'A',11,'o',0),('c',143.5,110.5,6.6,'X',11,'o',0),('c',167.5,110.5,6.6,'Y',11,'o',0),('p',185,105,207,116,'L',11),('p',213,105,236,116,'R',11)]),
 ('D',0x6f37f0b0,[('c',92.5,76.5,6.6,'B',11,'o',0),('c',116.5,76.5,6.6,'A',11,'o',0)]),
 ('D',0x6f15f880,[('c',13,11.8,7,'Y',12,'b',0),('c',65.5,34.8,7,'B',12,'b',0),('c',12.2,52,7,'A',12,'b',0)]),
 ('D',0x6f160910,[('c',15.3,15.8,7,'A',12,'b',0),('c',15.3,44.8,7,'A',12,'b',0)]),
 ('D',0x6f186790,[('c',104.8,108.5,7,'Y',12,'b',90)]),
 ('D',0x6f166550,[('m',20,69,50,88,6,37),('m',55,69,90,88,8,76)]),
 ('D',0x6f16e670,[('m',76,402,104,417,6,92),('m',6,427,36,441,6,24)]),
 ('D',0x6f162230,[('c',16.5,16,7.5,'Y',13,'b',0)]),
 ('D',0x6f32a450,[('c',12,11.5,7,'A',12,'b',0)]),
 ('D',0x6ce9f790,[('c',12.5,83.5,5.8,'B',10,'b',0),('c',36.5,83.5,5.8,'A',10,'b',0),('c',50.5,116.5,5.8,'Y',10,'b',0)]),
 ('D',0x6cf03830,[('c',31.9,30.2,15,'X',22,'o',0)]),('D',0x6cf04c80,[('c',31.8,30.2,15,'Y',22,'o',0)]),('D',0x6cf060d0,[('c',31.9,30.2,15,'A',22,'o',0)]),
 ('B',0x11e9ecf0,[('c',99.5,61,6.4,'B',11,'b',0),('c',198.5,61,6.4,'Y',11,'b',0),('c',220.5,61,6.4,'A',11,'b',0)]),
 ('B',0x131cc680,[('c',86,56.5,9,'B',15,'o',0),('c',86,84.3,9,'A',15,'o',0)]),
 ('B',0x131f5ff0,[('p',6,26,27,37,'L',11),('p',34,26,55,37,'R',11)]),
 ('B',0x1317b800,[('c',46.5,206,6.4,'X',11,'b',0),('c',145.5,244.5,6.4,'X',11,'b',0)])]
def hoja(m,s):
    b=m[s:s+0x50000]; n,pf=b[16],b[17]; w,h=struct.unpack_from('<HH',b,18); t=b[22]; np=256 if t==0x13 else 16; P=[]; assert pf==0 and t in(0x13,0x14) and n==1,(hex(s),n,pf,t)
    for k in range(np):
        kk=k if np==16 else ((k&~0x18)|((k&8)<<1)|((k&16)>>1)); r,g,bl,a=b[0x40+kk*4:0x44+kk*4]; P.append((r,g,bl,min(255,a*2)))
    p=0x40+np*4; I=[b[p+i] if t==0x13 else b[p+i//2]>>(4*(i&1))&15 for i in range(w*h)]; return w,h,8 if t==0x13 else 4,P,I
def dist(a,b):   # colores ya multiplicados por su opacidad
    return sum((a[i]*a[3]-b[i]*b[3])**2 for i in range(3))/65025+2*(a[3]-b[3])**2
def main():
    M={}
    for k,n in (('D',sys.argv[1]),('B',sys.argv[2])): f=open(n,'rb'); M[k]=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
    sal=b''; V=[]
    for c,s,L in H:
        w,h,bpp,P,I=hoja(M[c],s); O=I[:]; R=[]; lum=lambda q:sum(P[q][:3])
        near={}
        def cerca(col):
            col=tuple(col)
            if col not in near: near[col]=min(range(len(P)),key=lambda k:dist(P[k],col))
            return near[col]
        for ic in L:
            if ic[0]=='m':
                _,x0,y0,x1,y1,dx,corte=ic; vacio=I[y0*w+x0]
                for y in range(y0,y1):
                    f=I[y*w+x0:y*w+corte]; N=[vacio]*dx+f; N=(N+[vacio]*(x1-x0))[:x1-x0]; O[y*w+x0:y*w+x1]=N
                R.append((x0,y0,x1,y1)); continue
            if ic[0]=='c': _,cx,cy,r,l,alto,modo,giro=ic; x0,y0,x1,y1=int(cx-r),int(cy-r),int(cx+r)+1,int(cy+r)+1; den=lambda x,y:(x-cx)**2+(y-cy)**2<=r*r
            else: _,x0,y0,x1,y1,l,alto=ic; cx,cy=(x0+x1)/2,(y0+y1)/2; modo='o'; giro=0; den=lambda x,y:True
            D=[I[y*w+x] for y in range(y0,y1) for x in range(x0,x1) if den(x,y)]; op=[q for q in D if P[q][3]>200]
            fondo=(min if modo=='o' else max)(set(op),key=lum); cu={}
            for q in D:
                sat=max(P[q][:3])-min(P[q][:3])
                if sat>60: cu[q]=cu.get(q,0)+sat
            tinta=P[max(cu,key=cu.get)] if cu and ic[0]=='c' else ((255,255,255,255) if modo=='o' else (255,255,255,0)); F=P[fondo]
            a=Image.new('L',((x1-x0)*Q,(y1-y0)*Q)); fu=ImageFont.truetype(sys.argv[4],int(alto*Q*1.36)); g=ImageDraw.Draw(a); g.text(((cx-x0)*Q,(cy-y0)*Q),l,font=fu,fill=255,anchor='mm')
            bb=a.getbbox(); a2=Image.new('L',a.size); a2.paste(a.crop(bb),(round((cx-x0)*Q-(bb[2]-bb[0])/2),round((cy-y0)*Q-(bb[3]-bb[1])/2))); a=a2
            if giro: a=a.rotate(giro)
            a=a.resize((x1-x0,y1-y0),Image.BOX)
            for y in range(y0,y1):
                for x in range(x0,x1):
                    if not den(x+.0,y+.0): continue
                    v=a.getpixel((x-x0,y-y0))/255
                    O[y*w+x]=fondo if v<.04 else cerca(tuple(round(F[i]*(1-v)+tinta[i]*v) for i in range(4)))
            R.append((x0,y0,x1,y1))
        V.append((w,h,P,O)); sal+=struct.pack('<HHBBH',w,h,bpp,len(R),0); emp=lambda J,x0,x1,y:bytes(J[y*w+x0:y*w+x1]) if bpp==8 else bytes(J[y*w+x]|J[y*w+x+1]<<4 for x in range(x0,x1,2))
        for x0,y0,x1,y1 in R:
            if bpp==4: x0&=~1; x1=(x1+1)&~1
            a=b''.join(emp(I,x0,x1,y) for y in range(y0,y1)); b=b''.join(emp(O,x0,x1,y) for y in range(y0,y1)); s1=2166136261
            for q in a: s1=((s1^q)*16777619)&0xffffffff
            sal+=struct.pack('<IHHHH',s1,x0,y0,len(a)//(y1-y0),y1-y0)+bytes(p^q for p,q in zip(a,b)); sal+=bytes(-len(sal)%4)
    sal+=bytes(8); open(sys.argv[3],'wb').write(sal); print(len(sal),'bytes',len(H),'hojas')
    if len(sys.argv)>5:
        X=Image.new('RGB',(1640,1640),(50,85,140))
        for k,(w,h,P,O) in enumerate(V):
            im=Image.new('RGBA',(w,h)); im.putdata([P[q] for q in O]); q=max(1,400//max(w,h)) if w<256 else 1.6; im=im.resize((int(w*q),int(h*q)),0); X.paste(im,(k%4*410,k//4*410),im)
        X.save(sys.argv[5])
main()
