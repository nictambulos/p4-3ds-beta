# saltos.py entrada.bin salida.bin es|en : agrega al final de abajo.bin la lista de la pestana SALTOS (modulos/abajo/saltos.tsv)
# Formato: 'P4TV', tamano de ficha (128), 6 cantidades, 6 posiciones, 1 relleno (60 bytes) y fichas {u16 valor,u8 letra,u8,char[60],char[64]}
import sys,os,struct
AQUI=os.path.dirname(os.path.abspath(__file__))
def bloque(idioma):
    G=[[] for _ in range(6)]
    for l in open(AQUI+'/../../modulos/abajo/saltos.tsv',encoding='utf8'):
        if l[0]=='#': continue
        c,v,f,a,b,x,y=l.rstrip('\n').split('\t'); t=(x,y) if idioma=='en' else (a,b); t=[q.encode() for q in t]
        assert len(t[0])<60 and len(t[1])<64,l
        G[int(c)].append(struct.pack('<HBB60s64s',int(v),int(f),0,*t))
    n=[len(g) for g in G]; p=[60+128*sum(n[:i]) for i in range(6)]
    return struct.pack('<4sI6I6II',b'P4TV',128,*n,*p,0)+b''.join(b''.join(g) for g in G)
if __name__=='__main__':
    d=open(sys.argv[1],'rb').read(); i=d.find(b'P4TV'+struct.pack('<I',128)); d=d[:i] if i>0 else d
    d+=b'\0'*(-len(d)%4); assert len(d)==932352,len(d)
    open(sys.argv[2],'wb').write(d+bloque(sys.argv[3])); print(sys.argv[2],len(d))
