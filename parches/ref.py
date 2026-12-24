import re,bisect,sys
from p4 import *
import struct
W=[w(a) for a in range(B,B+cs,4)]
calls={}; lits={}; ent=set()
for i,v in enumerate(W):
    a=B+4*i
    if (v>>25)&7==5 and v>>28!=15:
        t=a+8+4*((v&0xffffff)-((1<<24) if (v>>23)&1 else 0)); calls.setdefault(t,[]).append((a,(v>>24)&1))
    lits.setdefault(v,[]).append(a)
    if v>>16==0xe92d or v>>12==0xe52de: ent.add(a)
for t,l in calls.items():
    if any(x[1] for x in l): ent.add(t)
ent=sorted(e for e in ent if B<=e<B+cs)
def fn(a): return ent[bisect.bisect_right(ent,a)-1]
def cad(a):
    o=a-B; e=mem.find(b'\0',o); return bytes(mem[o:e]).decode('latin1')
