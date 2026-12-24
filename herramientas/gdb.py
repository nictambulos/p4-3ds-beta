# gdb.py : cliente minimo del depurador del emulador (GDB=1 al abrir)
import socket,time,re,struct
class G:
    def __init__(s,port=24689):
        s.s=socket.create_connection(('127.0.0.1',port),3); s.s.settimeout(4); s.buf=b''; s.cmd('?')
    def env(s,b): s.s.send(b'$'+b+b'#%02x'%(sum(b)&255))
    def rx(s,t=4):
        s.s.settimeout(t)
        while 1:
            i=s.buf.find(b'#')
            if i>=0 and len(s.buf)>=i+3:
                r=s.buf[:i]; s.buf=s.buf[i+3:]; s.s.send(b'+'); return r[r.find(b'$')+1:]
            s.buf+=s.s.recv(65536)
    def cmd(s,b): s.env(b.encode() if isinstance(b,str) else b); return s.rx()
    def regs(s):
        g=s.cmd('g'); r=list(struct.unpack('<16I',bytes.fromhex(g[:128].decode())))
        return r
    def mem(s,a,n): return bytes.fromhex(s.cmd(f'm{a:x},{n:x}').decode())
    def u(s,a): return struct.unpack('<I',s.mem(a,4))[0]
    def bp(s,a): return s.cmd(f'Z0,{a:x},4')
    def nb(s,a): return s.cmd(f'z0,{a:x},4')
    def go(s): s.env(b'c')
    def para(s): s.s.send(b'\x03'); return s.rx()
    def hasta(s,a,t=4):
        s.bp(a); s.go()
        try: r=s.rx(t); ok=s.regs()
        except TimeoutError: s.para(); ok=None
        s.nb(a); return ok
