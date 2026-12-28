# incompatibles.py ORIGINAL.3dsx A.3dsx... : busca instrucciones que el emulador acepta y el ARM11 de la 3DS (ARMv6K + VFPv2) no tiene
import sys,struct; import capstone
md=capstone.Cs(capstone.CS_ARCH_ARM,capstone.CS_MODE_ARM)
def malo(x):
    c=x>>28
    if c==15:
        if x>>25&7==1 or x>>24&0xff==0xf4 and x>>20&1==0 or x>>24&0xff==0xf4: return 'neon'
        if x&0xfff000f0 in(0xf5700040,0xf5700050,0xf5700060): return 'barrera v7'
        return None
    if x&0x0fb00ef0==0x0eb00a00 and x&0x0f==x&0x0f and x>>4&0xf==0: return 'vmov inmediato (VFPv3)'
    if x&0x0fbe0e50==0x0eba0a40 or x&0x0fbe0ed0==0x0eba0a40 or x&0x0fbe0e50==0x0ebe0a40: return 'vcvt punto fijo (VFPv3)'
    if x&0x0fb00e10 in(0x0ea00a00,0x0e900a00): return 'vfma (VFPv4)'
    if x&0x0ff00000 in(0x03000000,0x03400000): return 'movw/movt'
    if x&0x0fe00070 in(0x07a00050,0x07e00050): return 'sbfx/ubfx'
    if x&0x0fe0007f==0x07c0001f or x&0x0fe00070==0x07c00010: return 'bfi/bfc'
    if x&0x0ff000f0==0x00600090: return 'mls'
    if x&0x0fd0f0f0==0x0710f010: return 'sdiv/udiv'
    if x&0x0fff0ff0==0x06ff0f30: return 'rbit'
    if x&0x0e000e00==0x0c000a00 or x&0x0f000e00==0x0e000a00:
        d=x>>8&1
        if d and (x>>22&1 or (x&0x0f000010==0x0e000000 and (x>>5&1 and x&0x0fb00000!=0x0eb00000 or x>>7&1 and x&0x0fb00000!=0x0eb00000))): return 'registro d16+'
    return None
def carga(f):
    d=open(f,'rb').read(); h,rh=struct.unpack_from('<HH',d,4); cs,=struct.unpack_from('<I',d,0x10); return d[h+3*rh:h+3*rh+cs]
if __name__=='__main__':
    base=carga(sys.argv.pop(1))
    for f in sys.argv[1:]:
        d=carga(f); n=0; print('==',f[-45:])
        for o in range(0,len(d)-3,4):
            x,=struct.unpack_from('<I',d,o)
            if d[o:o+4]==base[o:o+4]: continue
            m=malo(x)
            if m:
                i=next(md.disasm(d[o:o+4],0x100000+o),None); n+=1; print(' ',hex(0x100000+o),m,i and i.mnemonic+' '+i.op_str)
        print('  total',n)
    print('original:',sum(malo(struct.unpack_from('<I',base,o)[0]) is not None for o in range(0,len(base)-3,4)))
