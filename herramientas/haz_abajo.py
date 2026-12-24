# abajo.bin: letras + dibujos sueltos (se cargan una vez) y laminas/cabeceras (se leen al abrir cada pagina)
# cabecera del archivo: 8 u32: 'P4AB', tamano del bloque fijo, offset de laminas, offset de cabeceras, nlam, ncab, offset vidrio (dentro del bloque), 0
import struct,sys
from diseno2 import *
H565=lambda r,g,b:(r>>3)<<11|(g>>2)<<5|b>>3
def cuant(ims,n=256):
    """una paleta comun para varias imagenes RGB; devuelve paleta 565 y las imagenes en indices"""
    t=sum(i.width*i.height for i in ims); O=Image.new('RGB',(256,(t+255)//256)); px=b''.join(i.tobytes() for i in ims); px+=bytes(O.width*O.height*3-len(px)); O=Image.frombytes('RGB',O.size,px)
    q=O.quantize(n,Image.MEDIANCUT,dither=Image.Dither.NONE); q=O.quantize(palette=q,dither=Image.Dither.NONE) if 0 else q; p=(q.getpalette()+[0]*768)[:768]; b=q.tobytes(); r=[];k=0
    for i in ims: r.append(Image.frombytes('L',i.size,b[k:k+i.width*i.height])); k+=i.width*i.height
    return struct.pack('<256H',*[H565(*p[3*j:3*j+3]) for j in range(256)]),r
def columnas(i): return i.transpose(Image.ROTATE_270).tobytes() if 0 else b''.join(bytes(i.crop((x,0,x+1,i.height)).tobytes()[::-1]) for x in range(i.width))
# orden de las letras: indice por codigo -> U8 mapa[256] para 0x20..0xff
FUENTES=['ch','me','mi','gr','nu','hu']
def fijo():
    d=bytearray(); sp=[carta(i) for i in range(-1,22)]+[icono_clima(t,NG) for t in range(5)]+[icono_clima(t,BL) for t in range(5)]+[interruptor(0),interruptor(1)]+[rayita(GO),rayita(VP),rayita(AM)]+[icono_clima(t,c).resize((20,15),Image.LANCZOS) for c in(NG,BL) for t in range(5)]
    pal,ix=cuant(sp); nf=len(FUENTES); ns=len(sp)
    # tablas: paleta 512 | sprites ns*8 | fuentes nf*(256 u16 indice+...) 
    d+=pal; ts=len(d); d+=bytes(8*ns); tf=len(d); d+=bytes(8*nf)
    for k,i in enumerate(ix): struct.pack_into('<IHH',d,ts+8*k,len(d),i.width,i.height); d+=columnas(i)
    while len(d)&3: d.append(0)
    for k,n in enumerate(FUENTES):
        L=LE[n]; G=[c for c in L.G if ord(c)<256]; m=bytearray(256)
        for j,c in enumerate(G): m[ord(c)]=j+1
        struct.pack_into('<IHH',d,tf+8*k,len(d),1 if L.ang else 0,len(G)); q=len(d); d+=m; g0=len(d); d+=bytes(12*len(G))
        for j,c in enumerate(G):
            xo,yo,adv,im=L.G[c]
            if im is None: struct.pack_into('<IbbBBHH',d,g0+12*j,0,0,0,0,0,round(adv*16),0); continue
            a=im.point(lambda v:(v*32+127)//255); struct.pack_into('<IbbBBHH',d,g0+12*j,len(d),xo,yo,im.width,im.height,round(adv*16),0); d+=columnas(a)
        while len(d)&3: d.append(0)
    # vidrio de la tele: x0, n columnas, y por columna (fila de abajo, cuantas)
    M=Image.new('L',(320*Q,208*Q)); ImageDraw.Draw(M).polygon(P(VIDRIO),fill=255); M=M.resize((320,208),Image.BOX).point(lambda v:255 if v>=128 else 0); x0,y0,x1,y1=M.getbbox(); v=[]
    for x in range(x0,x1):
        c=[y for y in range(208) if M.getpixel((x,y))]; assert c and c[-1]-c[0]+1==len(c); v.append((207-c[-1],len(c)))
    of=len(d); d+=struct.pack('<4H',x0,x1-x0,sum(b for a,b in v),0)+b''.join(bytes(p) for p in v)
    while len(d)&3: d.append(0)
    return bytes(d),of,v,x0,M
def pagina(i): p,(x,)=cuant([i]); return p+columnas(x)
if __name__=='__main__':
    f,of,v,x0,M=fijo(); lam=[lam_hoy(),lam_ajustes(),lam_mapa(),lam_titulo()]+[lam_saltos(k) for k in range(6)]+[lam_vacia()]; cab=[cabecera(k,[n]+TABS[1:]) for n in('HOY','MAPA') for k in range(4)]
    a=32+len(f); a+=-a%512; b=a+len(lam)*(512+320*208); o=struct.pack('<4s7I',b'P4AB',len(f),a,b,len(lam),len(cab),of,0)+f; o+=bytes(a-len(o)); o+=b''.join(pagina(i) for i in lam); assert len(o)==b; o+=b''.join(pagina(i) for i in cab)
    open(S+'/abajo/abajo.bin','wb').write(o); print('abajo.bin',len(o),'fijo',len(f),'vidrio',x0,len(v),sum(n for _,n in v),'fuentes',{k:sum(g[3].width*g[3].height for g in LE[k].G.values() if g[3]) for k in FUENTES})
