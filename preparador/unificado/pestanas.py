# quita la pestana SALTOS: cambia b.c y las cabeceras de abajo.bin (queda HOY|MAPA, WIKI, AJUSTES)
import sys,struct,os
W=os.path.join(os.path.dirname(os.path.abspath(__file__)),'../work'); sys.path.insert(0,W); os.chdir(W)
import diseno2 as D; from diseno2 import *; from haz_abajo import cuant,columnas
TX=[0,86,202,320]
def cabecera(sel,nom):
    im,d=base(320,32,NG); d.rectangle((0,29.6*Q,320*Q,31*Q),fill=BL)
    for k in range(1,3):
        if k!=sel and k!=sel+1: x=TX[k]; d.polygon(P([(x+4,6),(x+6,6),(x-1,24),(x-3,24)]),fill=(90,84,70))
    a,b=TX[sel],TX[sel+1]; a=a if sel else -14; b=b if sel<2 else 336
    d.polygon(P([(a+3,3),(b+2,1),(b-8,33),(a-9,33)]),fill=RJ); d.polygon(P([(a+7,1.5),(b+6,-1),(b-4,33),(a-5,33)]),fill=BL); d.polygon(P([(a+9,3),(b+4,.5),(b-6,33),(a-3,33)]),fill=AM)
    for k,t in enumerate(nom):
        c=(TX[k]+TX[k+1])/2
        if k==sel: texto(im,c+1,23.5,t,20,NG,95,800,1,3,anc='m',mx=TX[k+1]-TX[k]-12)
        else: texto(im,c,21,t,15.5,(236,232,220),88,800,1,0,anc='m')
    return fin(im)
def pagina(i): p,(x,)=cuant([i]); return p+columnas(x)
def abajo(ent,sal,noms):
    b=bytearray(open(ent,'rb').read()); h=struct.unpack_from('<8I',b); o=h[3]; T=512+320*32; assert h[5]==8 and len(b)==o+8*T
    for g in range(2):
        for k,s in enumerate((0,1,1,2)): b[o+(g*4+k)*T:o+(g*4+k+1)*T]=pagina(cabecera(s,[noms[g]]+noms[2:]))
    open(sal,'wb').write(b)
def ver(f,sal):
    b=open(f,'rb').read(); h=struct.unpack_from('<8I',b); O=Image.new('RGB',(320*4,8*36//2+212*3)); 
    def im(o,H):
        p=struct.unpack_from('<256H',b,o); i=Image.new('RGB',(320,H)); i.putdata([0]*0); px=i.load()
        for x in range(320):
            for y in range(H): v=p[b[o+512+x*H+y]]; px[x,H-1-y]=(v>>11<<3,(v>>5&63)<<2,(v&31)<<3)
        return i
    for k in range(8): O.paste(im(h[3]+k*(512+10240),32),(k%4*320,k//4*36))
    for k in range(h[4]): O.paste(im(h[2]+k*(512+66560),208),(k%4*320,72+k//4*212))
    O.save(sal)
if __name__=='__main__':
    U=W+'/../unificado/'
    ver(U+'abajo_en.bin',sys.argv[1]+'/en0.png')
    abajo(U+'abajo_es.bin',U+'abajo_es3.bin',['HOY','MAPA','WIKI','AJUSTES']); abajo(U+'abajo_en.bin',U+'abajo_en3.bin',['TODAY','MAP','WIKI','OPTIONS'])
    ver(U+'abajo_en3.bin',sys.argv[1]+'/en3.png'); ver(U+'abajo_es3.bin',sys.argv[1]+'/es3.png')
