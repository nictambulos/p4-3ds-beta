# lamina por Persona (320x208): fondo, nombre, carta, historia. y cuadros con reborde y sombra
import struct,math
from PIL import Image,ImageDraw,ImageFont
from nombres import NOM,INF
Q=4; W,H=320,208; MW,MH=148,182
import os
F=os.environ.get('P4_FONT','/usr/share/fonts/truetype/ubuntu/UbuntuSans[wdth,wght].ttf'); FI=os.environ.get('P4_FONT_ITALIC','/usr/share/fonts/truetype/ubuntu/UbuntuSans-Italic[wdth,wght].ttf')
def fu(t,ancho=100,peso=800,it=0):
    f=ImageFont.truetype(FI if it else F,t); e=[a['name'] for a in f.get_variation_axes()]; f.set_variation_by_axes([ancho if b'idth' in n else peso for n in e]); return f
AR=['Fool','Magician','Priestess','Empress','Emperor','Hierophant','Lovers','Chariot','Justice','Hermit','Fortune','Strength','Hanged Man','Death','Temperance','Devil','Tower','Star','Moon','Sun','Judgement','World']
RO='0 I II III IV V VI VII VIII IX X XI XII XIII XIV XV XVI XVII XVIII XIX XX XXI'.split()
CO=[(40,150,200),(214,48,40),(66,96,190),(222,70,130),(190,40,40),(120,70,170),(236,90,140),(230,110,20),(40,130,120),(96,90,140),(20,150,110),(220,80,30),(50,140,170),(90,60,110),(40,150,190),(150,40,60),(120,60,50),(40,120,210),(70,80,170),(240,130,0),(30,140,90),(60,120,60)]
AM,NG,BL=(255,226,0),(16,14,12),(255,255,255)
P=lambda l:[(x*Q,y*Q) for x,y in l]
def rot(txt,f,col,ang,borde=0,cb=NG,sh=0):
    x0,y0,x1,y1=f.getbbox(txt,stroke_width=borde); w,h=x1-x0+8,y1-y0+8; im=Image.new('RGBA',(w,h),cb+(0,)); ImageDraw.Draw(im).text((4-x0,4-y0),txt,font=f,fill=col+(255,),stroke_width=borde,stroke_fill=cb+(255,))
    if sh: im=im.transform((int(w+h*sh),h),Image.AFFINE,(1,sh,-h*sh,0,1,0),Image.BICUBIC)
    return im.rotate(ang,Image.BICUBIC,expand=True) if ang else im
def ajusta(txt,tam,mx,ancho=100,peso=800,it=0):
    while 1:
        f=fu(tam,ancho,peso,it); b=f.getbbox(txt)
        if b[2]-b[0]<=mx: return f
        if ancho>76: ancho=max(75,ancho-5)
        else: tam-=2
def anc(f,u): return sum(round(f.getlength(p))+4 for p in u.split())-4
def lamina(i,bio):
    ar=max(0,min(21,INF[i][1]-1)); c=CO[ar]; nv=INF[i][2]
    osc=tuple(v*62//100 for v in c); cla=tuple(v+(255-v)*28//100 for v in c)
    im=Image.new('RGB',(W*Q,H*Q),AM); d=ImageDraw.Draw(im)
    for k in range(9): # rayos
        a=math.radians(-88+k*11); a2=a+math.radians(5); d.polygon(P([(60,230),(60+500*math.cos(a),230+500*math.sin(a)),(60+500*math.cos(a2),230+500*math.sin(a2))]),fill=(255,238,70))
    # franja diagonal con las rayas de colores
    def fr(a,b,col): d.polygon(P([(a+34,-2),(b+34,-2),(b-26,H),(a-26,H)]),fill=col)
    fr(-60,104,c); fr(104,108,BL); fr(108,113,(255,140,0)); fr(113,115,NG); fr(115,121,(232,40,30)); fr(121,123,BL); fr(123,126,(0,150,90))
    for k in range(-30,110,11): # trama de puntos hacia abajo
        for y in range(70,190,11):
            r=(y-60)/36; x=k+(y//11%2)*5.5
            if x+6<130-y*60/210: d.ellipse(P([(x-r,y-r),(x+r,y+r)]),fill=osc)
    n=rot(RO[ar],ajusta(RO[ar],150*Q,112*Q,100),cla,9); im.paste(n,(int(2*Q),int(12*Q)),n)
    # nombre
    d=ImageDraw.Draw(im); d.polygon(P([(126,14),(324,1),(324,41),(120,47)]),fill=(232,40,30)); d.polygon(P([(121,10),(324,-3),(324,36),(114,42)]),fill=NG)
    t=NOM[i].upper(); n=rot(t,ajusta(t,34*Q,176*Q,90),BL,3.6,0,NG,.16); im.paste(n,(int(132*Q),int(23*Q-n.height/2+(-5*Q if n.width>150*Q else -3*Q))),n)
    # carta del arcano
    k=Image.new('RGBA',(50*Q,68*Q),NG+(255,)); e=ImageDraw.Draw(k); r=lambda a,b,cc,dd,co:e.rectangle((a*Q,b*Q,cc*Q-1,dd*Q-1),fill=co)
    r(1,1,49,67,BL); r(4,4,46,64,NG); r(5,5,45,63,c); cx,cy=25*Q,31*Q
    for q in range(12):
        a=q*math.pi/6; e.polygon([(cx,cy),(cx+60*Q*math.cos(a),cy+60*Q*math.sin(a)),(cx+60*Q*math.cos(a+.26),cy+60*Q*math.sin(a+.26))],fill=cla)
    r(1,1,49,4,BL); r(1,1,4,67,BL); r(46,1,49,67,BL); r(4,52,46,64,NG); r(1,64,49,67,BL); e.ellipse((cx-15*Q,cy-15*Q,cx+15*Q,cy+15*Q),fill=NG); e.ellipse((cx-13*Q,cy-13*Q,cx+13*Q,cy+13*Q),fill=AM)
    n=rot(RO[ar],ajusta(RO[ar],18*Q,20*Q,100),NG,0); k.paste(n,(cx-n.width//2,cy-n.height//2),n); a=AR[ar].upper(); n=rot(a,ajusta(a,9*Q,38*Q,90),BL,0); k.paste(n,(cx-n.width//2,58*Q-n.height//2),n)
    s=Image.new('RGBA',k.size,NG+(255,)).rotate(-8,Image.BICUBIC,expand=True); im.paste(s,(260*Q,43*Q),s); k=k.rotate(-8,Image.BICUBIC,expand=True); im.paste(k,(257*Q,40*Q),k)
    # arcano y nivel
    a=AR[ar].upper(); n=rot(a,ajusta(a,19*Q,100*Q,90),NG,3.6,0,NG,.16); im.paste(n,(147*Q,int(45*Q)),n)
    l,v=('LEVEL',str(nv)) if nv>1 or i==1 else ('SECOND FORM','')
    n=rot(l,fu(10*Q,85),(232,40,30),0,0,NG,.16); im.paste(n,(145*Q,int(74*Q)),n)
    if v: q=rot(v,fu(25*Q,90),NG,0,0,NG,.16); im.paste(q,(145*Q+n.width+3*Q,int(66*Q)),q)
    # hoja de la historia
    d=ImageDraw.Draw(im); d.polygon(P([(139,104),(324,99),(324,184),(130,184)]),fill=NG); d.polygon(P([(135,100),(324,95),(324,180),(126,180)]),fill=BL)
    d.polygon(P([(135,100),(139,99.9),(130,180),(126,180)]),fill=c)
    # tira de abajo
    d.polygon(P([(0,186),(320,181),(320,208),(0,208)]),fill=NG); d.polygon(P([(0,184),(320,179),(320,181),(0,186)]),fill=BL)
    d.polygon(P([(138,187),(240,185),(234,206),(132,206)]),fill=AM); d.polygon(P([(248,185),(318,184),(312,206),(242,206)]),fill=(232,40,30))
    for x,sg in((19,-1),(111,1)): d.ellipse(P([(x-10,186.5),(x+10,206.5)]),fill=AM); d.polygon(P([(x-sg*4,190.5),(x-sg*4,202.5),(x+sg*6.5,196.5)]),fill=NG)
    im=im.resize((W,H),Image.BOX); d=ImageDraw.Draw(im)
    # texto a tamano real para que quede nitido
    for tam in(13,12,11,10,9,8):
        f=fu(tam,75,700); L=[]; u=''
        for p in bio.split():
            if anc(f,(u+' '+p).strip())>174: L.append(u); u=p
            else: u=(u+' '+p).strip()
        L.append(u); al=tam+1
        if len(L)*al<=77: break
    y=101+(76-len(L)*al)//2
    for q,u in enumerate(L):
        x=round(142-(y+q*al-100)*9/80)
        for p in u.split(): d.text((x,y+q*al-1),p,font=f,fill=NG); x+=round(f.getlength(p))+4
    return im
def rle(col):
    from haz_wiki import rle as r; return r(col)
def cuadros(p,fr):
    """pone reborde blanco y sombra a cada cuadro"""
    pal=list(struct.unpack('<256H',p)); rgb=[(v>>11<<3,(v>>5&63)<<2,(v&31)<<3) for v in pal]; mp=list(range(256)); lib=[]
    ds=sorted((sum((x-y)**2 for x,y in zip(rgb[a],rgb[b])),a,b) for a in range(1,256) for b in range(a+1,256)); us=set()
    for _,a,b in ds:
        if a in us or b in us: continue
        us|={a,b}; mp[b]=a; lib.append(b)
        if len(lib)==2: break
    wh,so=lib; pal[wh]=0xffff; pal[so]=0x0841; tb=bytes(mp); sal=[]
    from PIL import ImageChops as IC
    for f in fr:
        g=bytearray(136*176); k=0
        for x in range(136):
            y=0
            while f[k]:
                n=f[k]; k+=1
                if n<128: y+=n
                else: n-=127; g[x*176+y:x*176+y+n]=f[k:k+n].translate(tb); k+=n; y+=n
            k+=1
        im=Image.frombytes('L',(176,136),bytes(g)); m=im.point(lambda v:255 if v else 0)  # girado: x=alto (0 abajo), y=columna
        B=Image.new('L',(MH,MW)); T=B.copy(); T.paste(im,(4,3)); M=B.copy(); M.paste(m,(4,3)); D=M.copy()
        for a,b in((2,0),(-2,0),(0,2),(0,-2),(1,1),(1,-1),(-1,1),(-1,-1)):
            Z=B.copy(); Z.paste(m,(4+a,3+b)); D=IC.lighter(D,Z)
        SH=B.copy(); SH.paste(D,(-4,6)); R=B.copy(); R.paste(so,(0,0),SH); R.paste(wh,(0,0),D); R.paste(T,(0,0),M); r=R.tobytes()
        sal.append(b''.join(bytes(rle(r[x*MH:x*MH+MH])) for x in range(MW)))
    return struct.pack('<256H',*pal),sal
def compone(im,p,f):
    pal=struct.unpack('<256H',p); k=0; im=im.copy(); px=im.load()
    for x in range(MW):
        y=0
        while f[k]:
            n=f[k]; k+=1
            if n<128: y+=n
            else:
                for _ in range(n-127): v=pal[f[k]]; px[x,MH-1-y]=(v>>11<<3,(v>>5&63)<<2,(v&31)<<3); k+=1; y+=1
        k+=1
    return im
if __name__=='__main__':
    import pickle; R={a:(b,c) for a,b,c in pickle.load(open('../wiki/cuadros.pk','rb'))}; BIO={int(l.split('|',1)[0]):l.rstrip('\n').split('|',1)[1] for l in open('../wiki/bios.txt') if '|' in l}
    O=Image.new('RGB',(324*3,212*2))
    for n,i in enumerate([1,192,0xc5,0x43,0x68,0x95]):
        p,f=cuadros(R[i][0],R[i][1][:1]); O.paste(compone(lamina(i,BIO[i]),p,f[0]),(n%3*324,n//3*212))
    O.resize((O.width*3//2,O.height*3//2),Image.LANCZOS).save('../dia/g2.png')
