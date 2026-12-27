# haz_cia.py SALIDA.cia [cartel.png] : lanzador para el menu HOME. Parte de la plantilla MIT de RetroArchForwarder3DS y abre
# sdmc:/P4Port/Persona4Port.3dsx; los recursos del juego viven en sdmc:/3ds/Persona4Port/
import sys,struct,hashlib,os
from PIL import Image,ImageDraw,ImageFont
from cia import lz11
AQ=os.path.dirname(os.path.abspath(__file__)); TID=0x000400000F4B3D00; RUTA='sdmc:/P4Port/Persona4Port.3dsx'
AM,NE=(255,214,0,255),(24,22,26,255)
F=lambda s:ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',s)
def logo(w,h,chico=False):   # dibujo propio, no el de Atlus
    E=4; W,H=w*E,h*E; im=Image.new('RGBA',(W,H),(24,22,26,0)); d=ImageDraw.Draw(im); s=int(.16*H); m=3*E
    if chico: d.rectangle((0,0,W,H),fill=AM); d.polygon([(0,int(.72*H)),(W,int(.6*H)),(W,H),(0,H)],fill=NE); d.text((W//2,int(.36*H)),'P4',font=F(int(.62*H)),fill=NE,anchor='mm'); d.text((W//2,int(.84*H)),'BETA',font=F(int(.24*H)),fill=AM,anchor='mm')
    else:
        P=lambda a:[(s+a,a),(W-1-a,a),(W-1-s-a,H-1-a),(a,H-1-a)]
        d.polygon(P(m),fill=NE); d.polygon([(s+4*m-m//2,3*m),(W-4*m+m//2,3*m),(W-s-4*m+m,H-3*m),(4*m-m,H-3*m)],fill=AM)
        d.text((int(.32*W),int(.5*H)),'P4',font=F(int(.62*H)),fill=NE,anchor='mm')
        d.text((int(.7*W),int(.26*H)),'PORT',font=F(int(.2*H)),fill=NE,anchor='mm'); d.text((int(.685*W),int(.48*H)),'3DS',font=F(int(.23*H)),fill=NE,anchor='mm')
        d.polygon([(int(.555*W),int(.64*H)),(int(.83*W),int(.64*H)),(int(.80*W),int(.85*H)),(int(.525*W),int(.85*H))],fill=NE); d.text((int(.678*W),int(.745*H)),'BETA',font=F(int(.16*H)),fill=AM,anchor='mm')
    return im.resize((w,h),Image.LANCZOS)
mor=lambda i:((i&1)|((i>>1)&2)|((i>>2)&4),((i>>1)&1)|((i>>2)&2)|((i>>3)&4))
def losas(im,f):
    p=im.load(); o=bytearray()
    for ty in range(0,im.height,8):
        for tx in range(0,im.width,8):
            for i in range(64): x,y=mor(i); o+=struct.pack('<H',f(p[tx+x,ty+y]))
    return bytes(o)
r4=lambda c:(c[0]>>4)<<12|(c[1]>>4)<<8|(c[2]>>4)<<4|c[3]>>4
r565=lambda c:(c[0]>>3)<<11|(c[1]>>2)<<5|c[2]>>3
def lit(b):
    o=bytearray(struct.pack('<I',len(b)<<8|0x11))
    for i in range(0,len(b),8): o+=b'\0'+b[i:i+8]
    return bytes(o)
u=lambda b,o:struct.unpack_from('<I',b,o)[0]; ub=lambda b,o:struct.unpack_from('>I',b,o)[0]; al=lambda v:(v+63)&~63
def main():
    D=bytearray(open(AQ+'/plant/romfs/template.cia','rb').read())
    tik=al(u(D,0))+al(u(D,8)); tmd=tik+al(u(D,12)); N=tmd+al(u(D,16)); SG={0x10004:0x13c,0x10003:0x23c,0x10005:0x7c}
    tb=tik+4+SG[ub(D,tik)]; mb=tmd+4+SG[ub(D,tmd)]; assert D[N+0x100:N+0x104]==b'NCCH'; un=0x200<<D[N+0x18e]; X=N+u(D,N+0x1a0)*un; xh=u(D,N+0x1a8)*un; EH=N+0x200
    sec={}
    for i in range(10):
        e=X+16*i
        if D[e]: sec[D[e:e+8].rstrip(b'\0').decode()]=(i,X+0x200+u(D,e+8),u(D,e+12))
    _,o,n=sec['.code']
    for m,v in((b'FWD0CRE!',RUTA),(b'FWD0ROM!','')):
        k=D.index(m,o,o+n)+8; D[k:k+256]=v.encode().ljust(256,b'\0')
    _,o,n=sec['icon']; icon_o=o; assert D[o:o+4]==b'SMDH'
    for l in range(16):
        for a,c,t in((0,0x40,'Persona 4 (beta)'),(0x80,0x80,'Port no oficial de PS2 a 3DS'),(0x180,0x40,'Hecho con IA (Claude)')): D[o+8+l*0x200+a:o+8+l*0x200+a+2*c]=t.encode('utf-16le').ljust(2*c,b'\0')
    i,o,n=sec['banner']; b=bytes(D[o:o+n]); c0,w0=u(b,8),u(b,0x84); cg=lz11(b[c0:])
    im=Image.open(sys.argv[2]).convert('RGBA').resize((256,128),Image.LANCZOS) if len(sys.argv)>2 else logo(256,128)
    side=min(im.width,im.height); left=(im.width-side)//2
    g=im.crop((left,0,left+side,side)).resize((48,48),Image.LANCZOS).convert('RGB')
    D[icon_o+0x2040:icon_o+0x2040+0x480]=losas(g.resize((24,24),Image.LANCZOS),r565); D[icon_o+0x24c0:icon_o+0x24c0+0x1200]=losas(g,r565)
    cg=cg[:-0x10000]+losas(im,r4); q=lit(cg); B=bytearray(b[:c0]+q); B+=b'\0'*(-len(B)%32); struct.pack_into('<I',B,0x84,len(B)); B+=b[w0:w0+u(b,w0+12)]; assert len(B)<=n
    D[o:o+n]=B.ljust(n,b'\0'); struct.pack_into('<I',D,X+16*i+12,len(B))
    for a in(N+0x108,N+0x118,EH+0x200,EH+0x600): struct.pack_into('<Q',D,a,TID)
    for a in(tb+0x9c,mb+0x4c): struct.pack_into('>Q',D,a,TID)
    D[EH:EH+8]=b'P4Beta\0\0'; S=lambda a,l:hashlib.sha256(D[a:a+l]).digest()
    for i in range(10):
        e=X+16*i
        if D[e]: k=X+0x200-(i+1)*32; D[k:k+32]=S(X+0x200+u(D,e+8),u(D,e+12))
    D[N+0x1c0:N+0x1e0]=S(X,xh); D[N+0x160:N+0x180]=S(EH,u(D,N+0x180))
    I=mb+0xc4; C=I+64*0x24; k=N
    for i in range(struct.unpack_from('>H',D,mb+0x9e)[0]): r=C+i*0x30; l=struct.unpack_from('>Q',D,r+8)[0]; D[r+16:r+48]=S(k,l); k+=l
    D[I+4:I+36]=S(C,struct.unpack_from('>H',D,I+2)[0]*0x30); D[mb+0xa4:mb+0xc4]=S(I,64*0x24)
    open(sys.argv[1],'wb').write(D)
    v=Image.new('RGB',(560,180),(232,232,236)); v.paste(im.resize((384,192)).crop((0,6,384,186)),(10,0),im.resize((384,192)).crop((0,6,384,186))); v.paste(g.resize((96,96)),(430,42)); v.save('previa.png')
main()
