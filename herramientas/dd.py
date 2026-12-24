# dd.py DIR [FIN] : desensambla con literales y llamadas; "x DIR" = quien usa la constante; "c DIR" = quien llama
from ref import *
import sys
def lit(a):
    x=w(a)
    if (x&0x0f7f0000)==0x051f0000:
        q=a+8+(x&0xfff)*(1 if x&0x800000 else -1); return w(q)
def d(a,z):
    o=[]
    for i in range(a,z,4):
        k=next(md.disasm(bytes(mem[i-B:i-B+4]),i),None); s=(k.mnemonic+' '+k.op_str) if k else f'?{w(i):x}'
        if k and 'ldr' in k.mnemonic and '[pc, #' in s:
            q=i+8+int(k.op_str.split('#')[1].split(']')[0],16)
            v=w(q); s=s.split(',')[0]+f'={v:x}'
            if 0x4af000<=v<0x900000 and v-B<len(mem):
                t=bytes(mem[v-B:v-B+24]).split(b'\0')[0]
                if len(t)>4 and all(31<c<127 for c in t): s+=f'"{t.decode()}"'
        o.append(f'{i&0xfffff:05x} {s}')
    print(' | '.join(o),'\n')
if __name__=='__main__':
    A=sys.argv[1:]
    while A:
        k=A.pop(0)
        if k=='x':
            v=int(A.pop(0),16); print(f'{v:x} usada en',sorted({hex(fn(a)) for a in range(0x100000,0x4af000,4) if w(a)==v}))
        elif k=='c':
            v=int(A.pop(0),16); print(f'{v:x} llamada por',[(hex(c[0]),hex(fn(c[0]))) for c in calls.get(v,[])],'datos',[hex(a) for a in range(0x4af000,0x7f0000,4) if w(a)==v][:6],'lit',sorted({hex(fn(a)) for a in range(0x100000,0x4af000,4) if w(a)==v}))
        else:
            a=int(k,16); f=fn(a)
            if A and A[0].startswith('-'): z=int(A.pop(0)[1:],16)
            else: a=f; z=ent[ent.index(f)+1]
            d(a,z)
