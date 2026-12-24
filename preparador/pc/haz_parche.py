# haz_parche.py BASE FINAL SALIDA.h : diferencia entre dos .3dsx (copiar de la base / bytes nuevos) como cabecera de C
import sys,struct,zlib
a,b=(open(x,'rb').read() for x in sys.argv[1:3]); K=16; T={}
for i in range(0,len(a)-K,4): T.setdefault(a[i:i+K],i)
o=bytearray(); lit=bytearray(); i=0; d=0; ops=nl=0
def suelta():
    global lit,ops,nl
    if lit: o.extend(struct.pack('<BI',1,len(lit))+lit); ops+=1; nl+=len(lit); lit=bytearray()
def largo(p,q):
    n=0; L=min(len(a)-p,len(b)-q)
    while n+4096<=L and a[p+n:p+n+4096]==b[q+n:q+n+4096]: n+=4096
    while n<L and a[p+n]==b[q+n]: n+=1
    return n
while i<len(b):
    m=0; p=0
    if 0<=i-d<len(a): p=i-d; m=largo(p,i)
    if m<K:
        q=T.get(b[i:i+K])
        if q is not None and (r:=largo(q,i))>max(m,K-1): p,m=q,r
    if m>=K or (m>=9 and p==i-d): suelta(); o+=struct.pack('<BII',0,p,m); ops+=1; d=i-p; i+=m
    else: lit.append(b[i]); i+=1
suelta()
z=bytearray(); k=0
while k<len(o):
    if o[k]==0: p,m=struct.unpack_from('<II',o,k+1); z+=a[p:p+m]; k+=9
    else: m,=struct.unpack_from('<I',o,k+1); z+=o[k+5:k+5+m]; k+=5+m
assert z==b; open('literal.bin','wb').write(b''.join(b'' for _ in ()))
with open(sys.argv[3],'w') as f:
    f.write(f'#define BASE_N {len(a)}u\n#define BASE_C 0x{zlib.crc32(a):08x}u\n#define FIN_N {len(b)}u\n#define FIN_C 0x{zlib.crc32(b):08x}u\nstatic const unsigned char parche[]={{')
    f.write(','.join(map(str,o))+'};\n')
print('parche',len(o),'bytes;',ops,'tramos; bytes nuevos',nl)
