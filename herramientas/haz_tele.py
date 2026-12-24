# tele.bin: por cada destino de los saltos: valor, nombre, frase y la imagen ya inclinada dentro del vidrio de la tele
# 'P4TV', tamano de ficha, 6 cuentas, 6 posiciones, 0 | ficha: DEST(128) paleta(512) pixeles por columnas de abajo arriba
import sys,os,struct,pickle,re,collections; sys.path.insert(0,'/ruta/al/proyecto/work')
from diseno2 import *; from haz_abajo import cuant,H565,fijo
from PIL import ImageEnhance,ImageStat
from concurrent.futures import ProcessPoolExecutor
S='/ruta/al/proyecto'; F=S+'/tele/fotos/'; VW,VH=172,104
def _v():
    M=Image.new('L',(320*Q,208*Q)); ImageDraw.Draw(M).polygon(P(VIDRIO),fill=255); M=M.resize((320,208),Image.BOX).point(lambda v:255 if v>=128 else 0); x0,y0,x1,y1=M.getbbox(); return M,x0,x1,y0,y1,[(lambda c:(c[0],c[-1]+1))([y for y in range(208) if M.getpixel((x,y))]) for x in range(x0,x1)]
VM,VX0,VX1,VY0,VY1,VC=_v(); NPIX=sum(b-a for a,b in VC); REC=128+512+NPIX; REC+=-REC%4
def viñeta(w,h):
    v=Image.new('L',(w//4,h//4)); p=v.load()
    for y in range(h//4):
        for x in range(w//4): a=abs(x/(w/4-1)*2-1); b=abs(y/(h/4-1)*2-1); p[x,y]=int(150*max(0,min(1,(a**3.2+b**3.2)*.62)))
    return v.resize((w,h),Image.BICUBIC)
VI=viñeta(VW*2,VH*2)
def vidrio(im):
    """imagen derecha (172x104 o mayor) -> imagen RGB del recuadro del vidrio, inclinada y con aire de tele"""
    i=im.convert('RGB').resize((VW*2,VH*2),Image.LANCZOS); m=ImageStat.Stat(i.convert('L')).mean[0]; g=max(.55,min(1,(m+34)/104)); i=i.point([round(255*(v/255)**g) for v in range(256)]*3); i=ImageEnhance.Color(i).enhance(1.12); i=ImageEnhance.Contrast(i).enhance(1.08); i.paste((0,0,0),(0,0),VI)
    g=Image.new('L',i.size); d=ImageDraw.Draw(g); d.polygon([(30,0),(110,0),(30,VH*2),(-50,VH*2)],fill=20); d.polygon([(130,0),(150,0),(70,VH*2),(50,VH*2)],fill=16); i.paste((255,255,255),(0,0),g)
    a=math.radians(-INC); c,s=math.cos(a),math.sin(a); K=2; X=lambda x,y:((x/K-TCX)*c+(y/K-TCY)*s+VW/2)*2; Y=lambda x,y:(-(x/K-TCX)*s+(y/K-TCY)*c+VH/2)*2
    o=X(0,0),Y(0,0); co=(X(1,0)-o[0],X(0,1)-o[0],o[0],Y(1,0)-o[1],Y(0,1)-o[1],o[1]); e=Image.new('RGB',(i.width+8,i.height+8)); e.paste(i.resize(e.size),(0,0)); e.paste(i,(4,4)); co=(co[0],co[1],co[2]+4,co[3],co[4],co[5]+4)
    r=e.transform((320*K,208*K),Image.AFFINE,co,Image.BICUBIC).resize((320,208),Image.BOX); p=r.load()
    for y in range(VY0,VY1):
        if y&1:
            for x in range(VX0,VX1): p[x,y]=tuple(v*236//255 for v in p[x,y])
    return r
def ficha(val,t1,t2,im):
    r=vidrio(im); c=r.crop((VX0,VY0,VX1,VY1)); p,(ix,)=cuant([c]); b=bytearray()
    for k,(a,z) in enumerate(VC): b+=ix.crop((k,a-VY0,k+1,z-VY0)).tobytes()[::-1]
    t1=limpia(t1); f=3 if LE['gr'].ancho(t1)<=200 else 2
    if f==2: t1=corta('mi',t1,202)
    t2=corta('ch',limpia(t2),204); e1,e2=t1.encode(),t2.encode(); assert len(e1)<60 and len(e2)<64,(t1,t2)
    d=struct.pack('<HBB60s64s',val,f,0,e1,e2)+p+bytes(b); return d+bytes(REC-len(d))
def limpia(t): return ''.join({'…':'...','“':'"','”':'"','’':"'",'—':'-'}.get(c,c) for c in t if c in CH or c in '…“”’—')
def corta(f,t,mx):
    if LE[f].ancho(t)<=mx and len(t.encode())<62: return t
    while t and (LE[f].ancho(t+'...')>mx or len(t.encode())>58): t=t[:-1]
    return t.rstrip(' ,.;:')+'...'
# ---- fotos del recorrido
VID={0:('001',1400,'VELVET ROOM','Igor y Margaret te dan la bienvenida'),1:('002',3000,'RUMBO A INABA','El tren deja atrás la ciudad'),2:('003',2488,'CANAL DE MEDIANOCHE','A las doce, la tele se enciende sola'),3:('004',790,'DENTRO DE LA TELE','Una niebla amarilla lo cubre todo'),4:('005',1900,'¡PERSONA!','El despertar de Izanagi'),5:('006',293,'LA SOMBRA DE YOSUKE','En la licorería Konishi'),6:('007',608,'LA PRINCESA YUKIKO','En directo desde el castillo'),7:('008',1065,'EL NUEVO TEDDIE','¿Quién había ahí dentro?'),8:('009',280,'CARTAS EN LA NOCHE','Alguien escribe a oscuras'),9:('010',700,'PERSECUCIÓN','Una noche de lluvia'),10:('011',950,'EL CIELO','La batalla en el paraíso'),11:('012',1400,'LA DESPEDIDA','El último tren'),
 13:('014',1188,'EL OJO EN LA NIEBLA','Alguien los observa'),14:('015',666,'YOMOTSU HIRASAKA','La verdad detrás de todo'),15:('016',900,'UN MUNDO SIN NIEBLA','Así era en realidad'),16:('017',4830,'CRÉDITOS','Never More'),17:('018',1198,'LA FOTO','Fin'),18:('019',266,'EL POSTE','Niebla sobre el pueblo'),19:('020',266,'LA ANTENA','Niebla sobre el pueblo'),20:('OP1',280,'APERTURA','Pursuing My True Self'),21:('OP2',2906,'TRÁILER','Avance de la historia')}
def fvideo(v):
    n=f'{F}5_{v:03d}.png'
    if not os.path.exists(n):
        from p4m import P4M
        P4M(f'/ruta/a/la/sd/3ds/Persona4Port/movies/P4CT{VID[v][0]}.P4M').cuadro(VID[v][1]).save(n)
    i=Image.open(n).convert('RGB'); return i.crop((5,0,395,236)) if VID[v][0]!='017' else i.crop((20,10,380,228))
def foto(cat,v):
    if cat==5: return (0,fvideo(v))
    B_=None
    for k in range(3):
        n=f'{F}{cat}_{v:03d}_{k}.png'
        if not os.path.exists(n): continue
        i=Image.open(n).convert('RGB'); i.paste(i.crop((254,0,306,34)).transpose(Image.FLIP_LEFT_RIGHT),(306,0)); i=i.crop((68,2,338,165)); st=ImageStat.Stat(i.convert('L')); q=st.stddev[0]*(1 if st.mean[0]>14 else .3)*(1 if k else .8)
        if B_ is None or q>B_[0]: B_=(q,i)
    return B_ or (0,Image.new('RGB',(284,172)))
# ---- peleas
def fondo_pelea(k,jefe):
    q=2; c0,c1,c2=[((58,8,12),(104,16,20),(24,4,8)),((30,24,60),(58,46,110),(14,10,30)),((14,44,48),(24,82,86),(6,20,24)),((60,40,6),(118,84,8),(26,16,2))][k]; im=Image.new('RGB',(VW*q,VH*q),c0); d=ImageDraw.Draw(im); cx,cy=VW*q/2,VH*q*.62
    for r in range(12): a=r*math.pi/6+.12; d.polygon([(cx,cy),(cx+500*math.cos(a),cy+500*math.sin(a)),(cx+500*math.cos(a+.26),cy+500*math.sin(a+.26))],fill=c1)
    d.ellipse((cx-190,VH*q*.80,cx+190,VH*q*1.5),fill=c2); return im
def figura(u,alto):
    n=f'{S}/tele/em/{u:03d}.png'
    return silueta(n,alto,1.7,(3,4)) if os.path.exists(n) else None
def pelea(us,fl):
    q=2; im=fondo_pelea(3 if len(us)==1 and fl else hash(tuple(us))%3,0).convert('RGBA'); n=len(us); W_,H_=im.size
    pos={1:[(.5,.96,.90)],2:[(.30,.90,.70),(.70,.97,.76)],3:[(.5,.82,.60),(.22,.96,.70),(.78,.97,.70)],4:[(.36,.80,.54),(.68,.80,.54),(.18,.97,.64),(.82,.98,.64)],5:[(.5,.76,.5),(.26,.82,.52),(.76,.82,.52),(.12,.98,.6),(.88,.98,.6)]}[min(n,5)]
    for u,(x,y,h) in zip(us,pos):
        k=figura(u,int(h*H_))
        if k is None: continue
        mw=W_*(.92 if n==1 else .62 if n==2 else .46)
        if k.width>mw: k=k.resize((int(mw),int(k.height*mw/k.width)),Image.LANCZOS)
        im.alpha_composite(k,(max(0,min(W_-k.width,int(x*W_-k.width/2))),max(0,int(y*H_-k.height))))
    return im.convert('RGB')
def r_pelea(a): i,us,no,fl=a; return ficha(i,no[0],no[1],pelea(us,fl))
def r_foto(a): cat,v,t1,t2=a; q,i=foto(cat,v); return ficha(v,t1,t2,i)
def lista_peleas():
    from enemigos import PEL,ENC,NOM
    L=[]
    for i,p in enumerate(PEL):
        us=[u for u in ENC[p][3:8] if u]; 
        if not us or 'blank' in [NOM[u] for u in us]: continue
        c=collections.Counter(us); no=[NOM[u]+(f' ×{k}' if k>1 else '') for u,k in c.items()]; t1=no[0]; t2=', '.join(no[1:]) if len(no)>1 else ('Un enemigo' if len(us)==1 else f'{len(us)} enemigos'); L.append((i,us,(t1,t2),ENC[p][0]))
    return L
def basura(t): return sum(c=='?' for c in t)>max(2,len(t)*.25)
NAR=('','?','???','??????')
def lista_escenas(malas=()):
    O=pickle.load(open(S+'/tele/escenas.pkl','rb')); L=[]
    for i in range(872):
        a,b,fr,ar=O[i]; ok=[(q,t) for q,t,_,_ in fr if not basura(t) and re.search('[a-zA-Z]{3}',t)]
        if not ok or i in malas or any(re.search('archivo de prueba|[Pp]rueba de|prueba para',t) for _,t in ok[:3]): continue
        qs=collections.Counter(q for q,t in ok if q not in NAR and not basura(q) and q.lower() not in('narrador',)); top=[q for q,_ in qs.most_common(2)]
        t=re.sub(r'\s*\n\s*(> )?',' ',ok[0][1]); t=re.sub(r'^> ','',t).strip(); t=re.sub(r' > ',' ',t)
        t1=(' Y '.join(top) if top else f'ESCENA {a}-{b}').upper()
        if LE['mi'].ancho(limpia(t1))>200: t1=top[0].upper()
        t=re.sub(r' +([!?,.])',r'\1',t); t=re.sub(r'\*(\w+)\*','',t).strip() or t
        if not top:
            g=re.match(r'([^.!?]{6,46})\.\.\. (.+)',t)
            if g: t1,t=g[1].upper(),g[2]
        L.append((2,i,t1,t))
    return L
def piso(v): # nombre de cada piso, como los llama el juego
    E={1:('AL OTRO LADO','El plató donde espera Teddie'),2:('DORMITORIO SINIESTRO','Al otro lado de la tele'),3:('ZONA COMERCIAL TORCIDA','Al otro lado de la tele'),4:('LICORERÍA KONISHI','Al otro lado de la tele'),5:('CASTILLO DE YUKIKO','La puerta'),20:('BAÑO DE VAPOR','El vestuario'),40:('MARUKYU STRIPTEASE','Las butacas'),60:('VOID QUEST','La pantalla de título'),70:('VOID QUEST','El final'),80:('LABORATORIO SECRETO','El exterior'),100:('EL CIELO','Las puertas'),120:('DORMITORIO SINIESTRO','El camino a Magatsu Inaba'),121:('MAGATSU INABA','Piso 1'),122:('MAGATSU INABA','Piso 2'),129:('MAGATSU INABA','El final'),140:('ASHIHARA NAKATSU','La entrada')}
    if v in E: return E[v]
    for a,b,k,n,t in ((6,13,5,'CASTILLO DE YUKIKO','Piso'),(21,31,20,'BAÑO DE VAPOR','Sala'),(41,51,40,'MARUKYU STRIPTEASE','Piso'),(61,69,60,'VOID QUEST','Capítulo'),(81,89,80,'LABORATORIO SECRETO','Sótano'),(101,110,100,'EL CIELO','Paraíso'),(123,128,122,'MUNDO MANDALA','Magatsu Inaba, piso'),(141,153,140,'YOMOTSU HIRASAKA','Vía')):
        if a<=v<=b: return n,f'{t} {v-k}'
def malas(cat): # destinos que no se dejaron visitar en el recorrido
    r={}
    import glob
    for f in sorted(glob.glob(F+'res_g?.txt')):
        for l in open(f):
            a=l.split(None,3)
            if len(a)>=3 and int(a[0])==cat: r[int(a[1])]=a[2]
    return {k for k,v in r.items() if v!='ok'},set(r)
def nombres_txt(): # nombres.txt: cat valor|NOMBRE|frase
    r={}
    if os.path.exists(S+'/tele/nombres.txt'):
        for l in open(S+'/tele/nombres.txt'):
            if '|' in l: a,b,c=l.rstrip('\n').split('|'); x,y=a.split(); r[int(x),int(y)]=(b,c)
    return r
def lista_otras(cat):
    if cat==5: return [(5,v,VID[v][2],VID[v][3]) for v in sorted(VID)]
    ma,vi=malas(cat); N=nombres_txt(); L=[]
    for v in sorted(vi-ma):
        if (cat,v) in N:
            if N[cat,v][0]!='-': L.append((cat,v)+N[cat,v])
        elif cat==3 and piso(v): L.append((cat,v)+piso(v))
    return L
def arma(cats):
    ex=ProcessPoolExecutor(4); T=[]; tn=[];tp=[];p=60+4
    for c in range(6):
        if c not in cats: R=[]
        elif c==0: R=list(ex.map(r_pelea,lista_peleas(),chunksize=8))
        elif c==2: R=list(ex.map(r_foto,lista_escenas(malas(2)[0]),chunksize=8))
        else: R=list(ex.map(r_foto,lista_otras(c),chunksize=8))
        assert all(len(x)==REC for x in R); tn.append(len(R)); tp.append(p); T+=R; p+=len(R)*REC
    o=struct.pack('<4sI6I6III',b'P4TV',REC,*tn,*tp,0,0); assert len(o)==64; open(S+'/abajo/tele.bin','wb').write(o+b''.join(T)); print('tele.bin',p,'ficha',REC,'destinos',tn)
def vis(a): return vidrio(foto(*a)[1]).crop((VX0,VY0,VX1,VY1))
if __name__=='__main__':
    n=sys.argv[1]
    if n=='todo': arma([int(x) for x in sys.argv[2]] if len(sys.argv)>2 else range(6))
    if n=='hoja': # hoja CAT : todas las fotos ya dentro de la tele, para revisarlas
        c=int(sys.argv[2]); L=lista_otras(c); w,h=VX1-VX0,VY1-VY0; m=10; O=Image.new('RGB',(m*w,(len(L)+m-1)//m*(h+10)))
        with ProcessPoolExecutor(3) as ex: I_=list(ex.map(vis,[(c,x[1]) for x in L]))
        d=ImageDraw.Draw(O)
        for k,(x,i) in enumerate(zip(L,I_)): O.paste(i,(k%m*w,k//m*(h+10)+10)); d.text((k%m*w+2,k//m*(h+10)-1),(str(x[1])+' '+x[2]+' / '+x[3])[:32],fill=(255,255,0))
        O.save(S+'/dia/g3.png'); print(len(L))
    if n=='muestra':
        P_=lista_peleas(); E=lista_escenas(); print(len(P_),len(E)); print([(x[2],len(x[1])) for x in P_[::60]]); 
        for x in E[::37]: print(x[1:])
        ims=[vidrio(pelea(x[1],x[3])) for x in (P_[0],P_[1],P_[2],P_[60],P_[199],P_[300],P_[420],P_[560])]+[vidrio(foto(2,v)[1]) for v in (29,58,116,203,230,460,500,700)]
        O=Image.new('RGB',(180*4,114*4))
        for k,i in enumerate(ims): O.paste(i.crop((VX0,VY0,VX1,VY1)),(k%4*180,k//4*114),VM.crop((VX0,VY0,VX1,VY1)))
        O.resize((O.width*2,O.height*2),Image.LANCZOS).save(S+'/dia/g3.png')
