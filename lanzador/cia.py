import struct,subprocess as sp,os
def lz11(s):
    n=s[1]|s[2]<<8|s[3]<<16; p=4; o=bytearray()
    while len(o)<n:
        f=s[p]; p+=1
        for b in range(8):
            if len(o)>=n: break
            if not f&(0x80>>b): o.append(s[p]); p+=1; continue
            a=s[p]
            if a>>4==0: c=((a&15)<<4|s[p+1]>>4)+0x11; d=((s[p+1]&15)<<8|s[p+2])+1; p+=3
            elif a>>4==1: c=((a&15)<<12|s[p+1]<<4|s[p+2]>>4)+0x111; d=((s[p+2]&15)<<8|s[p+3])+1; p+=4
            else: c=(a>>4)+1; d=((a&15)<<8|s[p+1])+1; p+=2
            for _ in range(c): o.append(o[-d])
    return bytes(o)
