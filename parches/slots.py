import re
from p4 import *
M=bytes(mem)
def sl(a,b):
    r=[]
    for m in re.finditer(rb'(?<=\0)[A-Z][\x20-\x7e]{1,60}(?=\0)',M[a-B:b-B]): r.append((a+m.start(),m.group().decode()))
    return r
if __name__=='__main__':
    p=0
    for a,t in sl(0x5f2000,0x5f5200): print(('\n' if (a-p)>0x40 else '')+'%x+%d %s'%(a,a-p if p else 0,t),end=' | '); p=a
    print()
    for a,b in ((0x636780,0x636860),(0x641b00,0x641bc8),(0x64d180,0x64d500),(0x63e960,0x63ea60)):
        for x,t in sl(a,b): print('%x %s'%(x,t),end=' | ')
        print()
