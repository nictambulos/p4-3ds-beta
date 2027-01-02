import sys; sys.path.insert(0,'/ruta/al/proyecto/work')
from patch import *
TEST='test' in sys.argv; AA=4 if 'aa4' in sys.argv else 2 if 'aa2' in sys.argv else 0
p=P()
Q=0x988748; RUN=0x989961; LOG=0x10ab70; FOPEN=0x495b00; FWRITE=0x49a9ac; FCLOSE=0x4a223c; WAIT=0x48696c
def M(r,v):  # solo ARMv6K: sin movw/movt
    b=[v&(0xff<<k) for k in (0,8,16,24)]; b=[x for x in b if x] or [0]
    return f'mov {r}, #{b[0]}\n'+''.join(f'orr {r}, {r}, #{x}\n' for x in b[1:])
# v4: distingue aviso perdido de cuelgue real
msg=p.data(b'GPUFIX wait: %x of %x, irq %08lx err %08lx %08lx busy %08lx n %lu\0')
fn=p.data(b'sdmc:/p4_gpu.bin\0'); wb=p.data(b'wb\0')
CNT=DA+((ds+7)&~7); GSPH=0x98cc20; SVC=0x48ed94; IRQ=0x486634
rd=p.add(f"""
 push {{r4, lr}}
 mrc p15, #0, r4, c13, c0, #3
 str r0, [r4, #0x84]
 str r2, [r4, #0x88]
 {M('r3',0x40080)}
 str r3, [r4, #0x80]
 lsl r2, r2, #14
 orr r2, r2, #2
 str r2, [r4, #0x180]
 str r1, [r4, #0x184]
 {M('r0',GSPH)}
 ldr r0, [r0]
 bl #{SVC}
 pop {{r4, pc}}
""")
wr=p.add(f"""
 push {{r4, lr}}
 mrc p15, #0, r4, c13, c0, #3
 str r0, [r4, #0x84]
 str r2, [r4, #0x88]
 {M('r3',0x10082)}
 str r3, [r4, #0x80]
 lsl r2, r2, #14
 orr r2, r2, #2
 str r2, [r4, #0x8c]
 str r1, [r4, #0x90]
 {M('r0',GSPH)}
 ldr r0, [r0]
 bl #{SVC}
 pop {{r4, pc}}
""")
lv=p.data(b'GPUFIX nivel %lu\0')
wait=p.add(f"""
 push {{r4-r11,lr}}
 sub sp, sp, #0x114
 mov r4, r0
 mov r9, #0
again:
 {M('r2',0x05000000)}
 mov r3, #0
 mov r0, r4
 bl #{WAIT}
 cmp r0, #0
 beq mal
 cmp r9, #0
 bne done
 {M('r5',CNT)}
 ldr r1, [r5, #12]
 cmp r1, #0
 beq done
 ldr r1, [r5, #16]
 add r1, r1, #1
 cmp r1, #300
 movhs r1, #0
 strhs r1, [r5, #12]
 str r1, [r5, #16]
 b done
mal:
 {M('r0',0x400030)}
 add r1, sp, #32
 mov r2, #0x30
 bl #{rd}
 ldr r10, [sp, #72]
 {'orr r10, r10, #1' if 'testhang' in sys.argv else ''}
 {M('r5',CNT)}
 ldr r6,[r5]
 add r6,r6,#1
 str r6,[r5]
 cmp r6, #40
 bgt decide
 ldr r7,[r4]
 ldr r1,[sp,#40]
 str r1,[sp]
 ldr r1,[sp,#52]
 str r1,[sp,#4]
 str r10,[sp,#8]
 str r6,[sp,#12]
 ldr r3,[sp,#36]
 ldrh r2,[r4,#6]
 ldrh r1,[r4,#10]
 {M('r0',msg)}
 bl #{LOG}
 cmp r6, #1
 bne decide
 {M('r0',fn)}
 {M('r1',wb)}
 bl #{FOPEN}
 subs r8, r0, #0
 beq decide
 mov r0, r4
 mov r1, #1
 mov r2, #32
 mov r3, r8
 bl #{FWRITE}
 ldrh r2,[r4,#6]
 lsl r2, r2, #5
 mov r0, r7
 mov r1, #1
 mov r3, r8
 bl #{FWRITE}
 ldrh r6,[r4,#6]
lp:
 cmp r6, #0
 beq fin
 ldrb r1,[r7]
 cmp r1, #1
 bne nx
 ldr r0,[r7,#4]
 ldr r2,[r7,#8]
 mov r1, #1
 mov r3, r8
 bl #{FWRITE}
nx:
 add r7, r7, #32
 sub r6, r6, #1
 b lp
fin:
 {M('r0',0x302b3600)}
 {M('r2',0x119400)}
 mov r1, #1
 mov r3, r8
 bl #{FWRITE}
 mov r0, r8
 bl #{FCLOSE}
decide:
 {M('r1',0x17bff)}
 tst r10, r1
 bne reset
 add r9, r9, #1
 cmp r9, #3
 bgt reset
 mov r0, #5
 bl #{IRQ}
 b again
reset:
 {M('r5',CNT)}
 mov r1, #0
 str r1, [r5, #16]
 ldr r1, [r5, #12]
 add r1, r1, #1
 cmp r1, #3
 movhi r1, #3
 str r1, [r5, #12]
 ldr r2, [r5]
 cmp r2, #40
 bhi callado
 {M('r0',lv)}
 bl #{LOG}
callado:
 bl #{0x304578}
 mov r0, #0
 bl #{0x48d564}
 {M('r5',0x989960)}
 mov r6, #0
 str r6, [r5, #4]
 strb r6, [r5, #2]
 strb r6, [r5, #1]
 strb r6, [r5]
 mov r0, #1
 bl #{0x480f34}
 mov r0, #1
done:
 add sp, sp, #0x114
 pop {{r4-r11,pc}}
""")
p.put(0x482894,f'bl #{wait}')
HN=next((int(x[6:]) for x in sys.argv if x.startswith('hangn=')),60)
if 'testirq' in sys.argv or 'testhang' in sys.argv:  # pierde un aviso P3D de verdad
    t=p.add(f"""
 push {{r0-r3}}
 cmp r0, #5
 bne ok
 {M('r1',CNT)}
 ldr r2,[r1,#8]
 add r2,r2,#1
 str r2,[r1,#8]
 cmp r2,#{HN}
 bne ok
 pop {{r0-r3}}
 bx lr
ok:
 pop {{r0-r3}}
 b #{IRQ}
""")
    p.put(0x48d318,f'bl #{t}')
# si ya hubo un cuelgue, revisa la lista antes de enviarla
fl=p.add(f"""
 push {{r0-r7, lr}}
 {M('r2',CNT)}
 ldr r7, [r2, #12]
 cmp r7, #0
 beq fin2
 add r1, r0, r1
lp2:
 cmp r0, r1
 bhs fin2
 ldr r3, [r0]
 ldr r4, [r0, #4]
 uxth r5, r4
 lsl r6, r4, #4
 lsr r6, r6, #24
 cmp r5, #0x80
 cmpeq r7, #3
 biceq r3, r3, #2
 cmp r5, #0x104
 bne dib
 cmp r6, #3
 bne sig
 cmp r7, #2
 blo sig
 ldr r5, [r0, #16]
 and r2, r5, #0xf00
 cmp r2, #0x800
 biceq r5, r5, #0x70
 str r5, [r0, #16]
 b sig
dib:
 {M('r2',0x22e)}
 bic r5, r5, #1
 cmp r5, r2
 bne sig
 cmp r7, #3
 moveq r3, #0
sig:
 str r3, [r0]
 add r6, r6, #1
 bic r6, r6, #1
 add r0, r0, r6, lsl #2
 add r0, r0, #8
 b lp2
fin2:
 pop {{r0-r7, lr}}
 b #{0x48646c}
""")
p.put(0x482ae0,f'bl #{fl}')
# salida: SELECT+START, hecha por el hilo principal
QUIT=CNT+4
key=p.add("""
 ldr r3, [r3, #0x1c]
 and r3, r3, #12
 cmp r3, #12
 movne r3, #0
 tst r3, #4
 bx lr
""")
for x in (0x10af9c,0x10afcc): p.put(x,f'bl #{key}\nnop')
# marca 0x98ec4c: 1 salida de emergencia, 2 terminada, 3 el cierre normal ya estaba avisando al sistema (repetirlo se quedaria esperando)
# al final hay que avisar al menu HOME (0x4894c8, CloseApplication); sin ese aviso la consola se quedaba congelada con el juego ya cerrado
sal=p.add(f"""
 {M('r4',0x98ec4c)}
 ldr r0, [r4]
 cmp r0, #3
 beq fin
 mov r0, #1
 str r0, [r4]
 bl #{0x489528}
 mov r0, #2
 str r0, [r4]
 {M('r3',0x98cca8)}
 ldr r3, [r3]
 {M('r2',0x4894c8)}
 cmp r3, r2
 blxeq r3
fin:
 svc #0x03
esp:
 b esp
""")
# al salir se espera al hilo de avisos del sistema 2 s como mucho (antes, sin limite: si el juego estaba trabado, no salia nunca)
for d in (0x4895c8,0x489650,0x4896fc): p.put(d,'mov r2, #0x77000000')
for d in (0x4895cc,0x489654,0x489704): p.put(d,'mov r3, #0')
# salir desde el vigilante: se le pide al hilo principal; si en 3 s no empezo, o en 5 s mas no termino, se cierra a la fuerza
q=p.add(f"""
 {M('r4',QUIT)}
 mov r0, #1
 str r0, [r4]
 {M('r0',3000000000&0xffffffff)}
 mov r1, #0
 bl #{0x48eccc}
 {M('r4',0x940dbc)}
 ldr r0, [r4]
 cmp r0, #0
 beq ya
 {M('r0',5000000000&0xffffffff)}
 mov r1, #{5000000000>>32}
 bl #{0x48eccc}
ya:
 b #{sal}
""")
p.put(0x10b008,f'bl #{q}')
# --- HOME y cierre ---
# GUA: cuadro del ultimo paso de guardado. El juego guarda en varios pasos seguidos; cerrar en medio dejaba la partida a medias.
GUA=0x98ec48
for d,op in ((0x10d2b4,'mov ip, r1'),(0x10d408,'push {r4, r5, r6, lr}'),(0x10d54c,'push {r4, r5, r6, lr}')):
    g=p.add(f"push {{r2, r3}}\n{M('r2',0x940db4)}\nldr r2, [r2]\n{M('r3',GUA)}\nadd r2, r2, #1\nstr r2, [r3]\npop {{r2, r3}}\n{op}\nb #{d+4}")
    p.put(d,f'b #{g}')
# vigilante (cada decima desde 1,5 s sin avanzar; r7=decimas). Tres casos:
#  - ya se esta saliendo y no termina en 6 s: salida de emergencia (antes la consola quedaba trabada)
#  - HOME apretado con el juego trabado 8 s: salir; si estaba guardando, espera hasta 30 s
#  - HOME ya pidio cerrar: como antes
# En el menu HOME el juego esta en pausa a proposito (0x98ca90 bit 0 = activo): no cuenta como trabado. Antes se mataba solo a los 11 s
hm=p.add(f"""
 {M('r0',0x940dbc)}
 ldr r0, [r0]
 cmp r0, #0
 beq norm
 cmp r7, #60
 movlo r0, #0
 bxlo lr
 b #{sal}
norm:
 {M('r0',0x98ca90)}
 ldr r0, [r0]
 tst r0, #0x600
 bne cierre
 tst r0, #1
 moveq r7, #0
 moveq r0, #0
 bxeq lr
 {M('r0',0x98ca94)}
 ldrb r0, [r0]
 cmp r0, #0
 beq cierre
 cmp r7, #80
 blo cierre
 {M('r2',GUA)}
 ldr r2, [r2]
 cmp r2, #0
 beq cierre1
 {M('r3',0x940db4)}
 ldr r3, [r3]
 sub r3, r3, r2
 cmp r3, #90
 bhs cierre1
 cmp r7, #300
 movlo r0, #0
 bxlo lr
cierre1:
 mov r0, #1
 bx lr
cierre:
 b #{0x48950c}
""")
p.put(0x10aff4,f'bl #{hm}')
m=p.add(f"""
 push {{r4, lr}}
 {M('r4',QUIT)}
 ldr r4, [r4]
 cmp r4, #0
 beq go
 {M('r0',Q)}
 bl #{wait}
 mov r0, #0
 pop {{r4, pc}}
go:
 {M('r4',GUA)}
 ldr r4, [r4]
 cmp r4, #0
 beq libre
 {M('r0',0x940db4)}
 ldr r0, [r0]
 sub r0, r0, r4
 cmp r0, #60
 movlo r0, #1
 poplo {{r4, pc}}
libre:
 pop {{r4, lr}}
 b #{0x48a7b0}
""")
p.put(0x107f54,f'bl #{m}')
free=p.add(f'''
 push {{r0,lr}}
 {M('r1',RUN)}
 ldrb r1,[r1]
 cmp r1,#0
 beq go
 {M('r0',Q)}
 bl #{wait}
go:
 pop {{r0,lr}}
 str lr,[sp,#-4]!
 b #{0x48393c}
''')
p.put(0x483938,f'b #{free}')
if AA:
    st=p.add(f"orr r3, r3, #{0x1000000*(AA//2)}\nb #{0x482ce0}")
    p.put(0x101e98,f'bl #{st}')
    p.put(0x101e7c,'mov r0, #480'); p.put(0x102408,'mov r3, #480')
    if AA==4:
        p.put(0x101e78,'mov r1, #800'); p.put(0x102410,'mov r2, #80'); p.put(0x1023fc,'mov ip, #720')
if 'hd' in sys.argv or 'hd2' in sys.argv:
    X='hd2' in sys.argv
    st=p.add(M('ip',0x98992b)+f"mov lr, #2\nstrb lr, [ip]\n"+(f"orr r3, r3, #{0x1000000}\n" if X else ""))
    # lr se usa: guardar y volver
    p.cave=p.cave[:st-B-cs]
    st=p.add("push {r4, lr}\n"+M('ip',0x98992b)+"mov r4, #2\nstrb r4, [ip]\n"+(f"orr r3, r3, #{0x1000000}\n" if X else "")+f"bl #{0x482ce0}\npop {{r4, pc}}")
    p.put(0x101e98,f'bl #{st}'); p.put(0x101e78,'mov r1, #800'); p.put(0x102410,'mov r2, #80'); p.put(0x1023fc,'mov ip, #720')
    if X: p.put(0x101e7c,'mov r0, #480'); p.put(0x102408,'mov r3, #480')
    elif 'sinsuave' not in sys.argv:
        # suavizado: se dibuja a 800x480 y la GPU promedia de a dos lineas al pasar a pantalla; encender con L apretado lo quita
        SU=0x98eca0
        j=p.add(f"""
 push {{r1, r2, r3, lr}}
 bl #{0x48da28}
 bl #{0x48dcc0}
 {M('r1',SU)}
 mov r2, #0
 tst r0, #0x200
 moveq r2, #1
 str r2, [r1]
 mov r0, #240
 lsl r0, r0, r2
 pop {{r1, r2, r3, pc}}
"""); p.put(0x101e7c,f'bl #{j}'); j_su=j
        j=p.add(f"""
 push {{ip}}
 {M('r3',SU)}
 ldr ip, [r3]
 mov r3, #240
 lsl r3, r3, ip
 pop {{ip}}
 bx lr
"""); p.put(0x102408,f'bl #{j}')
        j=p.add(f"""
 push {{r4, lr}}
 {M('ip',0x98992b)}
 mov r4, #2
 strb r4, [ip]
 {M('ip',SU)}
 ldr r4, [ip]
 orr r3, r3, r4, lsl #24
 bl #{0x482ce0}
 pop {{r4, pc}}
"""); p.put(0x101e98,f'bl #{j}')
if 'es' in sys.argv:
    import lugares,avisos; lugares.aplicar(p); avisos.aplicar(p,RO)
# v7: causa del cuelgue del calendario. El juego gira 4 esquinas dejando z con basura:
# en PS2 basura*0=0, en 3DS NaN*0=NaN y la GPU real se cuelga al rasterizar.
if 'sinraiz' not in sys.argv:
    fz=p.add(f"""
 mov ip, #0
 str ip, [r1, #8]
 str ip, [r1, #0x14]
 str ip, [r1, #0x20]
 str ip, [r1, #0x2c]
 b #{0x47c9b8}
""")
    p.put(0x2901f8,f'bl #{fz}')
# prueba de profundidad: en la PS2 la manda el estado 6 (ZTEST), no los bits de profundidad del registro TEST
tz=p.add(f"""
 cmp r0, #3
 bne vuelve
 and r2, r1, #0x60000
 cmp r2, #0x40000
 blo vuelve
 {M('r3',0x93b570)}
 ldr r3, [r3, #0x30]
 cmp r3, #0
 bne igual
 tst r1, #0xff0
 biceq r1, r1, #0x60000
 orreq r1, r1, #0x20000
 b vuelve
igual:
 bic r1, r1, #0x60000
 orr r1, r1, #0x40000
vuelve:
 cmp r0, #0xf
 b #{0x107104}
""")
p.put(0x107100,f'b #{tz}')
VTX=0x93b570
gv=p.add(f"""
 ldr r1, [r0]
 ldr r2, [r0, #4]
 ldr r3, [r0, #8]
 lsl r1, r1, #1
 lsl r2, r2, #1
 lsl r3, r3, #1
 cmp r1, #0x93000000
 cmplo r2, #0x93000000
 cmplo r3, #0xA0000000
 ldrlo r2, lit
 blo #{0x10143c}
 cmp r3, #0xA0000000
 movhs r3, #0
 strhs r3, [r0, #8]
 ldr r2, lit
 ldr r3, [r2, #0xc]
 cmp r3, #0
 moveq r1, #0
 streq r1, [r0]
 streq r1, [r0, #4]
 beq #{0x10143c}
 ldr r1, [r2, #8]
 ldr r1, [r2, r1, lsl #2]
 add r3, r3, r3, lsl #1
 add r3, r1, r3, lsl #3
 ldr r1, [r3, #-24]
 str r1, [r0]
 ldr r1, [r3, #-20]
 str r1, [r0, #4]
 b #{0x10143c}
lit:
 .word {VTX}
""")
assert w(0x101438)==0xe59f217c
p.code[0x101438-B:0x10143c-B]=asm(f'b #{gv}',0x101438)
# opcion elegida en ventanas Si/No: amarillo del juego (la barra blanca no se dibuja)
assert p.code[0x313b14-B:0x313b18-B]==struct.pack('<I',0x64f0ff00); p.code[0x313b14-B:0x313b18-B]=struct.pack('<I',0xffe92000)
assert bytes(p.dat[0x637260-RO:0x637270-RO])==bytes([5]+[0]*11+[5]+[0]*3); p.dat[0x637260-RO]=0; p.dat[0x63726c-RO]=0
# v2: sin textos de depuracion en pantalla y marca de version
p.put(0x1a8df8,'mov r0, #0\nbx lr')
old=b'START: start the game. Hold SELECT 1 s: quit (any time)'; new=b'START: play. SELECT+START 1 s: quit. GPUFIX v11'+(b' 800' if 'hd' in sys.argv else b' 800AA' if 'hd2' in sys.argv else b' AA2' if AA==2 else b' AA4' if AA else b' normal'); assert len(new)<=len(old)
i=0x4b3b6c-RO; assert p.dat[i:i+len(old)]==old; p.dat[i:i+len(old)]=new.ljust(len(old),b'\0')
if 'es' in sys.argv:
    i=0x4b2fc4-RO; o=b'sdmc:/3ds/Persona4Port/es.bin'; assert p.dat[i:i+len(o)]==o; p.dat[i:i+len(o)]=o.replace(b'es.bin',b'e2.bin')
    # el cargador solo admitia 4 imagenes cambiadas: tabla nueva de 16 en 0x98f980
    assert w(0x10057c)==0xe3520004 and w(0x10058c)==0xe2840008 and w(0x1007d4)==0xe2895008
    p.put(0x10057c,'cmp r2, #16'); a=p.add("""
 ldr r0, k1
 bx lr
k1: .word 0x98f980
"""); b_=p.add("""
 ldr r5, k1
 bx lr
k1: .word 0x98f980
"""); p.put(0x10058c,f'bl #{a}'); p.put(0x1007d4,f'bl #{b_}')
# --- FPS: la GPU arranca mientras se arma el cuadro (antes: todo al final y la CPU esperando 8-10 ms) ---
if 'sinkick' not in sys.argv:
    CADA=next((int(x[5:]) for x in sys.argv if x.startswith('cada=')),48)
    ACT=0x989962
    vac=p.add(f"""
 push {{r4, lr}}
 {M('r0',0x9390b0)}
 ldr r1, [r0]
 {M('r0',0x98cca0)}
 ldr r0, [r0]
 bl #{0x48d4c4}
 pop {{r4, pc}}
""")
    # GX_ProcessCommandList: si la cola ya corre, vaciar la cache antes de agregar
    hp=p.add(f"""
 {M('r3',ACT)}
 ldrb r3, [r3]
 cmp r3, #0
 beq sigue
 push {{r0-r2, lr}}
 bl #{vac}
 pop {{r0-r2, lr}}
sigue:
 mov r3, #0
 b #{0x486470}
""")
    p.put(0x48646c,f'b #{hp}')
    def envoltura(fn): return p.add(f"""
 push {{r4, lr}}
 bl #{fn}
 pop {{r4, lr}}
 b #{kd}
""")
    kd=p.add(f"""
 {M('r3',CNT+20)}
 ldr r2, [r3]
 add r2, r2, #1
 cmp r2, #{CADA}
 movhs r2, #0
 str r2, [r3]
 bxlo lr
 {M('r3',Q)}
 ldrh r2, [r3, #6]
 cmp r2, #20
 bxhs lr
 push {{r0, r1, r4, lr}}
 mov r0, sp
 add r1, sp, #4
 bl #{0x481788}
 cmp r0, #0
 beq nada
 pop {{r0, r1}}
 lsl r1, r1, #2
 mov r2, #0
 bl #{fl}
 {M('r4',ACT)}
 ldrb r4, [r4]
 cmp r4, #0
 bne corre
 bl #{vac}
 {M('r0',Q)}
 bl #{0x486888}
corre:
 pop {{r4, pc}}
nada:
 add sp, sp, #8
 pop {{r4, pc}}
""")
    # fin de cuadro: si la cola ya termino antes de marcar el cambio de pantalla, hacer el aviso a mano
    re=p.add(f"""
 {M('r3',RUN)}
 ldrb r3, [r3]
 cmp r3, #0
 bne #{0x486888}
 ldrh r2, [r0, #6]
 ldrh r3, [r0, #0xa]
 cmp r3, r2
 blo #{0x486888}
 b #{0x482668}
""")
    p.put(0x482ab8,f'b #{re}')
    ea=envoltura(0x481b08); ee=envoltura(0x481c50)
    p.put(0x103de0,f'bl #{ea}')
    p.put(0x104aa8,f'bl #{ee}'); p.put(0x104b1c,f'bl #{ee}'); p.put(0x1046d0,f'b #{ee}')
# --- 2D: lo transparente no debe tapar lo que se dibuja despues ---
# TEST con AFAIL=FB_ONLY: en PS2 el pixel que no pasa la prueba de alfa pinta color pero NO escribe profundidad.
# Aca: 1) color sin profundidad; 2) solo profundidad donde alfa pasa la prueba. Si el lote baja de profundidad, queda como estaba.
if 'sinprof' not in sys.argv:  # tambien hace visible el mini mapa
    # ocupa el codigo de depuracion "DUMP 2D" (0x103c9c..0x103dc0) y "DUMP 3D" (0x104bb0..0x104bec); r4=0x93b570 r5=0x93d568
    dibuja=ea if 'sinkick' not in sys.argv else 0x481b08
    LIT=0x103ee8; p.code[LIT-B:LIT-B+4]=struct.pack('<I',0x988748)
    p.put(0x1048d0,f'b #{0x1048ec}')
    PAS=0x104bb0; p.put(PAS,f"""
 str r0, [r6, #0xfc]
 ldr r0, [r6, #0x20]
 orr r0, r0, #0x10
 str r0, [r6, #0x20]
 ldr r1, [r4, #0xc34]
 ldr r2, [r4, #0xc]
 mov r0, #0
 sub r2, r2, r1
 b #{dibuja}
""")
    def lit(r,i,a): return f"ldr {r}, [pc, #{a-(0x103c9c+4*i)-8}]"
    t2=[lit('r6',0,LIT),'ldr r0, [r6, #0xf0]',lit('r1',2,0x103f14)]+f"""ldr r1, [r1, #0x1c]
ldr r2, [r4, #0x14]
cmp r0, #0x61
cmpeq r2, #0
andeq r2, r1, #0x3000
cmpeq r2, #0x1000
bne #{0x103dc4}
ldr r0, [r6, #0xfc]
and r2, r1, #0xe""".split('\n')
    t2+=[lit('r3',len(t2),0x103c10)]+f"""ldrb r3, [r3, r2, lsr #1]
lsl r1, r1, #20
lsr r1, r1, #23
bic r1, r1, #1
cmp r1, #0xff
movhi r1, #0xff
lsl r3, r3, #4
orr r3, r3, r1, lsl #8
orr r3, r3, #1
str r3, [sp, #8]
mov r3, #0
cmp r2, #0xa
cmpne r2, #0xc
movne r3, #3
ldr r5, [r5, #-0xb6c]
cmp r5, #0
ldrbne r5, [r5, #0x10]
and r5, r5, #0xf
cmp r5, #4
orreq r3, r3, #2
ldr r2, [r4, #0xc34]
ldr ip, [r4, #0xc]
ldr lr, [r4, #8]
ldr lr, [r4, lr, lsl #2]
sub ip, ip, r2
add r2, r2, r2, lsl #1
add lr, lr, r2, lsl #3
mov r5, #0
bucle:
ldr r2, [lr, #8]
cmp r2, r5
blt #{0x103dc4}
mov r5, r2
ldrb r2, [lr, #0x17]
cmp r2, r1
orrhs r3, r3, #1
orrlo r3, r3, #2
add lr, lr, #0x18
subs ip, ip, #1
bne bucle
cmp r3, #1
beq #{0x103dc4}
mov r5, r0
str r3, [sp, #12]
bic r0, r0, #0x1000
bl #{PAS}
ldr r3, [sp, #12]
cmp r3, #2
beq fin
ldr r0, [sp, #8]
str r0, [r6, #0xf0]
bic r0, r5, #0xf00
bl #{PAS}
fin:
str r5, [r6, #0xfc]
mov r0, #0x61
str r0, [r6, #0xf0]
ldr r0, [r6, #0x20]
orr r0, r0, #0x10
str r0, [r6, #0x20]
b #{0x103de4}""".split('\n')
    t2='\n'.join(t2); n2=len(asm(t2,0x103c9c)); assert n2<=0x103dc4-0x103c9c,n2
    p.put(0x103c9c,t2)
# --- FPS: puente MIPS<->nativo reescrito (22% de la CPU) ---
def cuatro(src,dst,ex=''): return f""" ldmia {src}, {{r4,r6,r8,r10}}
 asr r5, r4, #31
 asr r7, r6, #31
 asr r9, r8, #31
 asr r11, r10, #31
 stmia {dst}, {{r4-r11}}
"""
def cuatro64(src,dst): return cuatro(src,dst).replace('{r4,r6,r8,r10}','{r4-r11}',1)
if 'sinpuente' not in sys.argv:
    # 0x10cf18: ip=funcion traducida; argumentos nativos r0-r3,s0-s7 y pila
    p.put(0x10cf18,f"""
 push {{r0-r3}}
 push {{r4-r11, lr}}
 sub sp, sp, #0xc4
 add r1, sp, #0xe8
 add r0, sp, #0x40
 mov r3, sp
 b #{0x10cd68}
""")
    cuerpo=f"""
 ldr r2, [pc, #{0x10ce2c-0x10cd68-8}]
 str r1, [r2]
"""+cuatro('r1!','r0!')+cuatro('r1!','r0!')+cuatro('r1!','r3!')+cuatro('r1!','r3!')+f"""
 vstmia r0, {{s0-s7}}
 mov r4, #0
 mov r5, #0
 mov r6, #0
 mov r7, #0
 mov r8, #0
 mov r9, sp
 add r2, r0, #0x20
 stmia r2, {{r4-r9}}
 sub r0, r0, #0x40
 blx ip
 ldrd r0, r1, [sp, #0xa0]
 vldr s0, [sp, #0xb0]
 add sp, sp, #0xc4
 pop {{r4-r11, lr}}
 add sp, sp, #16
 bx lr
"""
    assert len(asm(cuerpo,0x10cd68))<=0x10ce2c-0x10cd68,len(asm(cuerpo,0x10cd68))
    p.put(0x10cd68,cuerpo)
    # 0x10cf44(ctx,destino): si el destino es uno de los 543 trampolines, llamar directo a la funcion traducida
    dr=p.add(f"""
 cmp r1, #0
 beq #{0x10ce94}
 {M('r2',0x47b9bc)}
 sub r3, r1, r2
 cmp r3, #0x1940
 bhs viejo
 push {{r4-r11, lr}}
 ldr ip, [r1, #8]
 sub sp, sp, #0xbc
 add r2, sp, #0x40
"""+cuatro64('r0!','r2!')+cuatro64('r0!','r2!')+f"""
 ldmia r0!, {{r4-r11}}
 stmia r2!, {{r4-r11}}
 ldr r1, [r0, #0x14]
"""+cuatro64('r1','sp')+f"""
 mov r4, #0
 mov r5, #0
 mov r6, #0
 mov r7, #0
 mov r8, #0
 mov r9, sp
 {M('r3',0x940db8)}
 stmia r2, {{r4-r9}}
 sub r4, r0, #0x60
 str sp, [r3]
 sub r0, r2, #0x60
 blx ip
 ldr r0, [sp, #0xa0]
 ldr r2, [sp, #0xb0]
 asr r1, r0, #31
 str r2, [r4, #0x70]
 strd r0, r1, [r4, #0x60]
 add sp, sp, #0xbc
 pop {{r4-r11, pc}}
viejo:
 b #{0x10cf4c}
""")
    p.put(0x10cf44,f'b #{dr}')
# encuadre: la escena llena la pantalla con lo que el juego tiene hecho (sin bordes vacios a los lados)
if 'sinzoom' not in sys.argv:
    # copia de la funcion que fija el angulo, con la ventana al 80%: el ancho visible vuelve a ser el del juego original
    Z0=p.add(f"""
 push {{r4, lr}}
 sub sp, sp, #8
 mov r4, r0
 vldr s15, z1
 vmul.f32 s0, s0, s15
 bl #{0x492108}
 vldr s15, z2
 vmul.f32 s0, s0, s15
 vldr s15, z3
 vstr s0, [sp, #4]
 vmul.f32 s0, s0, s15
 vstr s0, [sp]
 mov r1, sp
 mov r0, r4
 bl #{0x47cae4}
 add sp, sp, #8
 pop {{r4, pc}}
z1:
 .word {struct.unpack('<I',struct.pack('<f',3.14159265/360))[0]}
z2:
 .word {struct.unpack('<I',struct.pack('<f',0.8))[0]}
z3:
 .word {struct.unpack('<I',struct.pack('<f',4/3))[0]}
""")
    for a in (0x132c64,0x132e70,0x1a60b0,0x295088,0x29aa1c,0x29fb6c,0x2a5cac,0x2ab064,0x2fb2ec): p.put(a,f'bl #{Z0}')
# mapa de viaje: la foto aerea viene con otra marca de orden (1) que el port no ordenaba; el panel izquierdo va pegado al borde de la pantalla ancha
if 'sinancho' not in sys.argv:   # pantallas sin 3D (guardar/cargar...): tambien a todo el ancho
    assert struct.unpack_from('<I',p.code,0x102468-B)[0]==0xcaffffe2; p.put(0x102468,'nop')
if 'sinmapa' not in sys.argv:
    p.put(0x106d58,'cmp r3, #0')
    M0=p.add("""
 mrs r0, cpsr
 add r2, r4, #0x90
 add ip, r4, #0x12c
 vldr s0, m80
a1:
 vldr s1, [r2]
 vsub.f32 s1, s1, s0
 vstr s1, [r2]
 add r2, r2, #12
 cmp r2, ip
 bne a1
 vneg.f32 s0, s0
 vstr s0, [sp, #0x14]
 msr cpsr_f, r0
 bx lr
m80:
 .word 0x42a00000
""")
    M1=p.add("""
 ldr r3, [r4]
 cmp r3, #4
 bxls lr
 add r2, r4, #0x90
 add ip, r4, #0x12c
 vldr s0, m80
a1:
 vldr s1, [r2]
 vadd.f32 s1, s1, s0
 vstr s1, [r2]
 add r2, r2, #12
 cmp r2, ip
 bne a1
 bx lr
m80:
 .word 0x42a00000
""")
    p.put(0x2a86a0,f'bl #{M0}'); p.put(0x2a879c,f'bl #{M1}')
# pantalla de abajo nueva (C compilado en funciones que el juego nunca usa)
if 'sinabajo' not in sys.argv:
    SY=p.modulo('abajo','a.c',texto=0x1089f4,ancho=0x108988,caja=0x108c6c,sprintf_=0x4a637c,memcmp_=0x499d70,pronos=0x3141c8,arcano=0x1905f0,fin_dibujo=0x10a48c)
    # texturas 3D con tramado y mejor nitidez a distancia; sin el +20% de brillo que quemaba los claros
    if 'sintex' not in sys.argv:
        SY.update(p.modulo('tex','t.c','-O2',('-fno-unroll-loops','-DSESGO=-0xA0')))
        p.put(0x102a20,f'beq #{0x102f38}')
        p.put(0x102f38,f"""str ip, [sp, #0x30]
str r4, [sp, #0x38]
mov r1, lr
mov r2, r5
mov r3, sp
bl #{SY['fila']}
b #{0x102ba8}""")
        p.put(0x102bf4,f"""ldr r0, [sp, #0x40]
ldr r1, [sp, #0x34]
ldr r2, [sp, #0x10]
mov r3, sp
bl #{SY['niveles']}
b #{0x102e4c}""")
        # rampa de luz de los personajes (se multiplica x2): sin borde quemado, sombra suave
        for a,v0,v1 in ((0x1022a0,26,22),(0x1022a4,12,3),(0x1022a8,112,104),(0x1022ac,28,25),(0x1022b0,108,102),(0x1022b4,110,107),(0x1022b8,44,12),(0x1022bc,10,3),(0x1022c0,46,13),(0x10229c,.35,0.),(0x102280,.65,1.)):
            assert abs(struct.unpack_from('<f',p.code,a-B)[0]-v0)<1e-5; struct.pack_into('<f',p.code,a-B,v1)
        if 'brillo' not in sys.argv: p.code[0x104b5c-B:0x104b60-B]=struct.pack('<I',0xff000000)
    if 'sinsombra' not in sys.argv:
        # la sombra redonda de los personajes queda a 2 unidades del piso y el piso la tapaba: margen de profundidad
        ZOFF=int(next((a[5:] for a in sys.argv if a.startswith('zoff=')),'0x350625'),16)
        disco=p.add(f"push {{r4, r5, r6, lr}}\nb #{0x2c0bdc}")
        dib=ee
        # sombra con la silueta real (el port se saltaba la "camara de sombra" del juego)
        if 'sinsilueta' not in sys.argv:
            NM=0x1040fc
            if 'sinniebla' not in sys.argv: NN=p.modulo('niebla','n.c',defs=(('-DTRAZAR',) if 'retr' in sys.argv else ('-DKOMAS',) if 'komas' in sys.argv else ()) + (('-DNIEBLA_ESTILO',) if 'estilo' in sys.argv else ()),LOGF=0x10ab70,matriz_o=0x1040fc,flecha=0x481b08); NM=NN['nmat']; p.put(0x1044d4,f"bl #{NN['retr']}") if 'sinniebla' not in sys.argv else None
            SS=p.modulo('sombra','s.c',defs=('-DCERCA=0x98ecf4','-DLEJOS=900.f','-DFUERZA=.45f','-DALTO=6.f','-DGRUESO=7.f')+(('-DCUENTA',) if 'cuenta' in sys.argv else ()),a_lista=0x26913c,corre=0x2b7b70,luz=0x2b3f6c,matriz_o=NM,uniforme_o=0x1015ec,disco=disco,malla=ee)
            p.put(0x104e58,f"bl #{SS['captura']}"); p.put(0x10493c,f"bl #{SS['uniforme']}"); p.put(0x104aa8,f"bl #{SS['dibuja']}")
            dib=SS['dibuja']; p.put(0x2c0810,f"b #{SS['sombra']}")
            if 'solojug' not in sys.argv: p.put(0x2c0bd8,f"b #{SS['sombra']}")
        SO=p.add(f"""
 ldr ip, [r4, #0x18]
 ldr ip, [ip, #4]
 add ip, ip, #1
 cmp ip, #0xff000000
 bne #{dib}
 push {{r4, r5, r6, lr}}
 ldr r4, ctx
 ldr r5, zoff
 str r5, [r4, #0xe4]
 ldr r5, [r4, #0x20]
 orr r5, r5, #0x10
 str r5, [r4, #0x20]
 bl #{ee}
 mov r5, #0
 str r5, [r4, #0xe4]
 ldr r5, [r4, #0x20]
 orr r5, r5, #0x10
 str r5, [r4, #0x20]
 pop {{r4, r5, r6, pc}}
ctx:
 .word 0x988748
zoff:
 .word {ZOFF}
""")
        p.put(0x104b1c,f'bl #{SO}')
    # piezas pegadas al borde en el modo ampliado: circulo de la fecha, cabezas, minimapa y cartel del lugar
    if 'sinborde' not in sys.argv:
        ST=0x98e520; hud=p.add
        CEN=struct.unpack('<I',struct.pack('<f',-60.))[0]
        vx=hud(f"""
 vldr s15, [r0]
 ldr r1, est
 ldr r3, [r1, #40]
 ldr ip, [r1, #48]
 ldr r1, [r1]
 cmp r1, #0
 bne corre
 orrs r1, r3, ip
 beq #{0x101440}
 ldr r1, [r2, #0x10]
 cmp r1, #0
 beq reparte
 vldr s14, izq
 vcmpe.f32 s15, s14
 vmrs apsr_nzcv, fpscr
 bls #{0x101440}
 vldr s14, der
 vcmpe.f32 s15, s14
 vmrs apsr_nzcv, fpscr
 bge #{0x101440}
reparte:
 cmp ip, #0
 bne banda
 vcvt.s32.f32 s14, s15
 ldr r1, [r0, #4]
 ldr ip, abajo
 cmp r1, ip
 blt arriba
 tst r3, #0x80000000     @ bit alto: los mismos cortes tambien abajo
 moveq r3, #500
 orreq r3, r3, #0x1f40000
arriba:
 bic r3, r3, #0x80000000
 vmov ip, s14
 cmp ip, r3, lsr #16
 ldr r1, ochenta
 bge corre
 orr r1, r1, #0x80000000
 uxth r3, r3
 cmp ip, r3
 ldrge r1, centro
 b corre
banda:
 vldr s14, ban0
 vsub.f32 s14, s15, s14
 vldr s13, ban1
 vmul.f32 s14, s14, s13
 vldr s13, ochenta
 vcmpe.f32 s14, s13
 vmrs apsr_nzcv, fpscr
 vmovgt.f32 s14, s13
 vcmpe.f32 s14, #0
 vmrs apsr_nzcv, fpscr
 bge suma
 mov r1, #0
corre:
 cmp r1, #1
 beq escala
 cmp r1, #2
 beq tele
 vmov s14, r1
suma:
 vadd.f32 s15, s15, s14
 ldr r1, [r2, #0xc]
 ldr r3, [r2, #8]
 add ip, r1, #1
 str ip, [r2, #0xc]
 ldr r3, [r2, r3, lsl #2]
 add r1, r1, r1, lsl #1
 add r3, r3, r1, lsl #3
 b #{0x101488}
escala:                  @ fondos: todo estirado por igual (x*1.25 - 80)
 vldr s13, cuarto
 vmul.f32 s14, s15, s13
 vldr s13, ochenta
 vsub.f32 s14, s14, s13
 b suma
cuarto:
 .word 0x3e800000
tele:                    @ marco de tele al elegir orden: en la PS2 el borde del televisor tapaba lo que sobraba
 vldr s13, tel0
 vmul.f32 s14, s15, s13
 vldr s13, tel1
 vsub.f32 s14, s14, s13
 b suma
tel0:
 .word 0x3ec28f5c
tel1:
 .word 0x42f33333
est:
 .word {ST}
izq:
 .word {struct.unpack_from('<I',p.code,0x101598-B)[0]}
der:
 .word {struct.unpack_from('<I',p.code,0x10159c-B)[0]}
ochenta:
 .word 0x42a00000
abajo:
 .word 0x43960000
centro:
 .word {CEN}
ban0:
 .word 0x43ae8000
ban1:
 .word {struct.unpack('<I',struct.pack('<f',80/211))[0]}
""")
        p.put(0x10143c,f'b #{vx}')
        mk=hud(f"""
 push {{r4, lr}}
 bl #{0x49a2c8}
 ldr r1, est
 ldr r1, [r1, #4]
 strh r1, [r4, #0x1a]
 pop {{r4, pc}}
est:
 .word {ST}
""")
        p.put(0x274b9c,f'bl #{mk}'); p.put(0x3065cc,f'bl #{mk}')
        an=hud(f"""
 ldrh r3, [r4, #0x1a]
 ldr r2, [r4, #8]
 tst r3, #0x30
 bxeq lr
 ldr ip, est
 tst r3, #0x20
 ldr r3, mas
 orreq r3, r3, #0x80000000
 str r3, [ip]
 bx lr
est:
 .word {ST}
mas:
 .word 0x42a00000
""")
        de=hud(f"""
 ldrh r3, [r4, #0x1a]
 ldr r4, [r4]
 tst r3, #0x30
 ldrne r2, est
 movne r3, #0
 strne r3, [r2]
 bx lr
est:
 .word {ST}
""")
        p.put(0x2b7b84,f'bl #{an}'); p.put(0x2b7c24,f'bl #{de}')
        def env(F,val,des,slot):
            w0=struct.unpack_from('<I',p.code,F-B)[0]; assert w0>>16 in (0xe92d,0xe52d),hex(w0)
            a=hud(f"""
 ldr ip, est
 str lr, [ip, #{slot}]
 ldr lr, modo
 ldr lr, [lr]
 cmp lr, #0
 ldrne lr, val
 str lr, [ip, #{des}]
 bl orig
 ldr ip, est
 mov lr, #0
 str lr, [ip, #{des}]
 ldr pc, [ip, #{slot}]
orig:
 .word {w0}
 b #{F+4}
est:
 .word {ST}
modo:
 .word 0x939054
val:
 .word {val}
""")
            p.put(F,f'b #{a}')
        env(0x1a0158,0x42a00000,0,8)   # circulo, fecha y clima
        env(0x18819c,0x42a00000,0,12)  # cabezas del grupo
        env(0x328064,0x42a00000,0,16)  # cabezas de la pelea
        env(0x31f3a0,0x10,4,20)        # cartel del lugar
        if 'sintele' not in sys.argv:  # marco y nieve de la tele al elegir orden: hasta el borde de la pantalla (x*1.38-121.6)
            env(0x14a6bc,2,0,68); env(0x14a7a4,2,0,72); env(0x149c30,2,0,76)
            for a,v0,v1 in ((0x149f60,211.,202.),(0x14a4a0,211.,202.),(0x14a6a4,211.,202.),(0x14a8a4,19.,2.)):  # el borde de arriba quedaba bajo; la nieve, una fila mas
                assert struct.unpack_from('<f',p.code,a-B)[0]==v0; struct.pack_into('<f',p.code,a-B,v1)
            assert struct.unpack_from('<I',p.code,0x14a7f0-B)[0]==0xe3a08003; struct.pack_into('<I',p.code,0x14a7f0-B,0xe3a08004)
            assert abs(struct.unpack_from('<f',p.dat,0x7613d4-RO)[0]-.94937)<1e-4; struct.pack_into('<f',p.dat,0x7613d4-RO,.94937*1.047)
            v0=struct.unpack_from('<f',p.dat,0x76157c-RO)[0]; assert .8<v0<1.2,v0; struct.pack_into('<f',p.dat,0x76157c-RO,v0*1.047)
        if 'sinrueda' not in sys.argv:  # rueda de ordenes y listas del combate: pegadas al borde izquierdo (la franja roja de ayuda ya va entera)
            assert struct.unpack_from('<I',p.code,0x14d210-B)[0]==struct.unpack_from('<I',p.code,0x14d078-B)[0]==0xe12fff33
            ru=hud(f"""
 ldr ip, est
 str lr, [ip, #80]
 ldr lr, modo
 ldr lr, [lr]
 cmp lr, #0
 beq ya
 ldr lr, franja
 cmp r3, lr
 beq ya
 ldr lr, val
 str lr, [ip]
ya:
 blx r3
 ldr ip, est
 mov lr, #0
 str lr, [ip]
 ldr pc, [ip, #80]
est:
 .word {ST}
modo:
 .word 0x939054
franja:
 .word 0x1472e8
val:
 .word 0xc2a00000
""")
            for a in (0x14d078,0x14d210): p.put(a,f'bl #{ru}')
        if 'sinnivel' not in sys.argv:  # subida de nivel: la rayita azul que empieza en x=0 se estiraba y tapaba las rayas que ya hay de -51 a 0 (con un corrimiento minimo no se estira)
            assert struct.unpack_from('<I',p.code,0x2e0b20-B)[0]==0xe12fff33
            p.put(0x2e0b20,f'bl #{hud(f"""
 ldr ip, est
 str lr, [ip, #84]
 ldr lr, modo
 ldr lr, [lr]
 cmp lr, #0
 ldrne lr, val
 str lr, [ip]
 blx r3
 ldr ip, est
 mov lr, #0
 str lr, [ip]
 ldr pc, [ip, #84]
est:
 .word {ST}
modo:
 .word 0x939054
val:
 .word 0x3a83126f
""")}')
        env(0x34390c,0x42a00000,0,64)  # barajado: bandas negras, botones y textos juntos en la esquina
        env(0x3411ac,0x42a00000,0,60)  # barajado y descartar: bandas negras, botones y textos juntos en la esquina
        env(0x336f3c,0x42a00000,0,32)  # botones de ayuda de los menus: a la derecha
        # Habilidad y Objeto a todo el ancho: panel del personaje a la izquierda, lista estirada desde ahi hasta la banda (cortes en x: panel | nombres | costes)
        env(0x18b460,241|520<<16,40,44); env(0x318890,219|505<<16,40,44)
        # la descripcion (Y: Ver) no se reparte: cruzaba el corte de los costes y sus letras se separaban o deformaban
        junto=ST+88
        for F in (0x1ac0a0,0x1ac22c,0x1ac2c4):
            w0=struct.unpack_from('<I',p.code,F-B)[0]; assert w0 in (0xe92d40f0,0xe92d4010,0xe1a0c003),hex(w0)
            p.put(F,f"""b #{hud(f"""
 ldr ip, est
 ldr ip, [ip, #40]
 cmp ip, #0
 beq orig
 push {{r4, r5}}
 ldr r4, gua
 str ip, [r4]
 str lr, [r4, #4]
 ldr r5, est
 ldr ip, alto
 str ip, [r5, #40]
 pop {{r4, r5}}
 bl orig
 ldr ip, gua
 ldr lr, [ip]
 ldr ip, est
 str lr, [ip, #40]
 ldr ip, gua
 ldr pc, [ip, #4]
orig:
 .word {w0}
 b #{F+4}
est:
 .word {ST}
gua:
 .word {junto}
alto:
 .word {200|0x7000<<16}
""")}""")
        assert struct.unpack_from('<I',p.code,0x336538-B)[0]==0xeafea9df
        p.put(0x336538,f'b #{hud(f"""
 ldr ip, menu
 ldr ip, [ip]
 cmp ip, #0
 ldrne ip, [ip, #0x10]
 tst ip, #6
 beq orig
 ldr ip, modo
 ldr ip, [ip]
 cmp ip, #0
 beq orig
 ldr ip, est
 str lr, [ip, #52]
 str ip, [ip, #48]
 bl orig
 ldr ip, est
 mov lr, #0
 str lr, [ip, #48]
 ldr pc, [ip, #52]
orig:
 b #{0x2e0cbc}
est:
 .word {ST}
modo:
 .word 0x939054
menu:
 .word 0x7642dc
""")}')
        def llamada(a,val):  # una sola llamada, corrida
            w0=struct.unpack_from('<I',p.code,a-B)[0]; assert w0>>24==0xeb; d=a+8+4*((w0&0xffffff)-((w0&0x800000)<<1))
            p.put(a,f'bl #{hud(f"""
 ldr ip, est
 str lr, [ip, #36]
 ldr lr, modo
 ldr lr, [lr]
 cmp lr, #0
 ldrne lr, val
 str lr, [ip]
 bl #{d}
 ldr ip, est
 mov lr, #0
 str lr, [ip]
 ldr pc, [ip, #36]
est:
 .word {ST}
modo:
 .word 0x939054
val:
 .word {val}
""")}')
        # ficha de la Persona (subir de nivel, cartas, Sala de Terciopelo): fondo estirado, retrato al borde derecho, paneles al izquierdo
        if 'sinficha' not in sys.argv:
            env(0x30f8cc,400|400<<16|1<<31,40,56); llamada(0x30fcc0,1)
            for a in (0x30fd44,0x30fdb4,0x30fe2c): llamada(a,0x42a00000)
        for a in (0x2ebc98,0x2ebcc0): llamada(a,0xc2a00000)  # dinero del menu de pausa: a la izquierda
        # la fecha no se dibuja mientras esten las cabezas de la pelea (chocaban)
        def antes(F,t):
            w0=struct.unpack_from('<I',p.code,F-B)[0]; d=F+8+((w0&0xffffff)<<2 if not w0&0x800000 else ((w0&0xffffff)-0x1000000)<<2)
            p.put(F,f'b #{hud(t+chr(10)+f" b #{d}"+chr(10)+f"est:{chr(10)} .word {ST}{chr(10)}marco:{chr(10)} .word 0x939048{chr(10)}menu:{chr(10)} .word 0x7642dc")}')
        antes(0x328064,"""
 ldr r2, marco
 ldr r2, [r2]
 ldr r3, est
 str r2, [r3, #28]
""")
        if 'sinficha' not in sys.argv:  # ficha de la Persona: la silueta de la fecha tapaba las rayas de arriba a la derecha
            antes(0x30f8cc,"""
 push {r2, r3}
 ldr r2, marco
 ldr r2, [r2]
 ldr r3, est
 str r2, [r3, #28]
 pop {r2, r3}
""")
        antes(0x1a0158,"""
 mov ip, #0x760000       @ en combate (y en Resultado / subida de nivel) la fecha no se dibuja
 orr ip, ip, #0x4400
 ldr ip, [ip, #0x9c]
 cmp ip, #0
 bxne lr
 ldr ip, est
 ldr ip, [ip, #28]
 ldr r3, marco
 ldr r3, [r3]
 sub r3, r3, ip
 cmp r3, #3
 bxlo lr
 ldr ip, menu
 ldr ip, [ip]
 cmp ip, #0
 ldrne ip, [ip, #0x10]
 bics ip, ip, #1
 bxne lr
""")
        # todas las capas del minimapa
        capa=hud(f"""
 ldr ip, base
 sub ip, r0, ip
 cmp ip, #0x1e0
 bhi #{0x2b7b70}
 push {{r4, lr}}
 ldr r4, est
 ldr ip, modo
 ldr ip, [ip]
 cmp ip, #0
 ldrne ip, val
 str ip, [r4]
 bl #{0x2b7b70}
 mov ip, #0
 str ip, [r4]
 pop {{r4, pc}}
base:
 .word 0x794c30
est:
 .word {ST}
modo:
 .word 0x939054
val:
 .word 0xc2a00000
""")
        p.put(0x2d871c,f'bl #{capa}')
        # texto automatico: espera segun las letras de cada texto, medido en tiempo real (reloj de la consola) y no en cuadros:
        # con el juego a 20 cuadros la espera se alargaba. Una unidad = 2^23 tics = 31 ms. Frase normal ~3 s; sin voz nunca mas de 4,5 s.
        # Con voz (canal 1, ficha en 0x8d2ba0+0x134) no pasa hasta que termina de sonar y 0,4 s mas: antes la frase larga perdia el final
        LET=0x8c024e; T0=0x98ec38; au=0 if 'autosi' in sys.argv else 1
        esp=hud(f"""
 push {{r0, r1, r3, r4, r5, lr}}
 svc #0x28
 lsr r4, r0, #23
 orr r4, r4, r1, lsl #9
 mov r5, r4
 ldr r1, [sp, #4]
 ldr r2, ini
 cmp r1, #1
 strls r4, [r2]
 ldr r3, [r2]
 sub r4, r4, r3
 ldr r2, aut
 ldr r2, [r2]
 cmp r2, #{0 if au else 77}
 beq no
 cmp r1, #4
 bls no
 push {{r4, r5, lr}}
 ldr r0, voz
 ldr r0, [r0]
 bl #{0x110090}
 pop {{r4, r5, lr}}
 sub r0, r0, #1
 cmp r0, #1
 ldr r2, ini
 strls r5, [r2, #4]
 ldr r0, [r2, #4]
 sub r0, r5, r0
 cmp r0, #14
 bls no
 ldr r2, [r6, #0x20]
 mov ip, #32
lin:
 cmp r2, #0
 beq fin
 ldr r0, [r2, #0x1c]
let:
 cmp r0, #0
 addne ip, ip, #1
 ldrne r0, [r0, #0x28]
 bne let
 ldr r2, [r2, #0x24]
 b lin
fin:
 cmp ip, #144
 movhi ip, #144
 cmp r4, ip
 bls no
 pop {{r0, r1, r3, r4, r5, lr}}
 b #{0x279ffc}
no:
 pop {{r0, r1, r3, r4, r5, lr}}
 ldr r2, tec
 b #{0x279fa0}
aut:
 .word 0x93fb60
tec:
 .word {LET}
ini:
 .word {T0}
voz:
 .word 0x8d2cd4
""")
        p.put(0x279f9c,f'b #{esp}'); p.put(0x1108ec,'nop'); p.put(0x110a1c,f'b #{0x1108f0}')
    # niebla por distancia (el port nunca la dibujaba)
    if 'sinniebla' not in sys.argv and 'sinsilueta' not in sys.argv:
        p.put(0x103de0,f"bl #{NN['plano']}")
    # inicio de pelea: todos entran corriendo hacia el enemigo, como el protagonista
    if 'sinpelea' not in sys.argv: p.put(0x120c48,f"b #{0x121140}")
    # pesca: la funcion que coloca el corcho (0x19d22c) guarda una posicion de tres numeros en un hueco de dos y el tercero pisa
    # el r4 de quien la llama: la consola se cerraba siempre al picar el pez. Hueco de 0x10 a 0x18 bytes ('sinpesca' lo quita)
    if 'sinpesca' not in sys.argv:
        p.put(0x19d234,'sub sp, sp, #0x18')
        for a in (0x19d2fc,0x19d34c,0x19d3ac,0x19d3cc): p.put(a,'add sp, sp, #0x18')
    # girar hacia un punto: -180 y +180 grados son la misma direccion, pero el port veia 360 por girar y no terminaba nunca
    # (el primer ataque de la primera pelea, con el enemigo justo enfrente, dejaba el combate esperando para siempre)
    if 'singiro' not in sys.argv:
        p.put(0x176814,f"""bl #{p.add("""
        vldr s14, c180
        vcmpe.f32 s15, s14
        vmrs apsr_nzcv, fpscr
        vsubgt.f32 s15, s15, s14
        vsubgt.f32 s15, s15, s14
        vneg.f32 s14, s14
        vcmpe.f32 s15, s14
        vmrs apsr_nzcv, fpscr
        vsublt.f32 s15, s15, s14
        vsublt.f32 s15, s15, s14
        vmov.f32 s0, s15
        bx lr
        c180: .word 0x43340000
        """)}""")
    # el juego guarda el color de cada vertice suelto en +12; el port lo leia en +24 (siempre 0): cartas del barajado y brillos invisibles
    p.put(0x104470,'ldr r6, [r2, #0xc]')
    KA=p.modulo('depura','k.c',pinta=0x107588,camara=0x2761b8,marco=0x47cba4)
    for a in(0x2dadb8,0x2dae34,0x2daec8,0x2daf30,0x2dafdc,0x2db118,0x2db164,0x2db1b0,0x2db1fc,0x2db250,0x2db2a0,0x2db2ec,0x2db628,0x2db684): p.put(a,f"bl #{KA['cara']}")
    # nombres de los atributos al subir de nivel la Persona (tabla 0x5e4850)
    for a,o,t in((0x5e4828,b'Strength',b'Fuerza\0Agilidad\0'),(0x5e4838,b'Endurance',b'Resistencia\0Suerte\0'),(0x762ce0,b'Magic',b'Magia\0')):
        i=a-RO; assert p.dat[i:i+len(o)+1]==o+b'\0' and not any(p.dat[i+len(o):i+len(t)]),hex(a); p.dat[i:i+len(t)]=t
    for q,v0,a in((0x5e485c,0x762ce8,0x5e482f),(0x5e4860,0x762cf0,0x5e4844)): assert q not in relocs and struct.unpack_from('<I',p.dat,q-RO)[0]==v0; struct.pack_into('<I',p.dat,q-RO,a)
    # boton circular: correr sin tener que apretar al tope absoluto, tambien en diagonal
    if 'sinpalanca' not in sys.argv:
        PL=p.modulo('palanca','p.c',defs=('-DNADA=24.f','-DTOPE=80.f'))
        assert w(0x11091c)==0xe1dd40fe,hex(w(0x11091c)); pl=p.add(f"push {{r0, r1, r2, r3, ip, lr}}\nadd r0, sp, #{24+12}\nmov r1, r5\nbl #{PL['palanca']}\npop {{r0, r1, r2, r3, ip, lr}}\nb #{0x110960}"); p.put(0x11091c,f'b #{pl}')
    # modelos con partes transparentes en mazmorras: color sin profundidad, como la PS2 (las sombras salian recortadas)
    if 'sindoble' not in sys.argv:
        DB=p.modulo('doble','d.c',defs=(('-DDIARIO',) if 'doblelog' in sys.argv else ())+(('-DLADO=1',) if 'lado1' in sys.argv else ()),dibuja=ee,alfa=0x481f98,prof=0x481f6c,LOGF=0x10ab70,cara=0x481eac,vacia=0x48d4c4)
        p.put(0x104b1c,f"bl #{DB['doble']}")
        pz=p.add(f"push {{r5, lr}}\nbl #{DB['pieza']}\npop {{r5, pc}}"); p.put(0x104aa8,f"bl #{pz}"); assert w(0x104ab0)==0xe5952008; p.put(0x104ab0,'mov r2, r0')   # caras duplicadas
    # aros y discos de los efectos (effPolygonRing.c): el port leia la Y y la Z del punto anterior; el disco salia ovalado y sin
    # cerrar (cuerpo de las sombras de mazmorra). Al acabar cada radio se rehacen: y=0, z=radio*seno ([sp+8])
    if 'sinaro' not in sys.argv:
        for fin,ini,vs in ((0x23d60c,0x23d4bc,((-0x60,None),(-0x54,0x38),(-0x48,0x48),(-0x3c,0x58))),(0x23e670,0x23e558,((-0x54,0x30),(-0x48,0x40),(-0x3c,0x50)))):
            assert w(fin)>>24==0x1a
            t="vldr s15, [sp, #8]\nvldr s13, cero\n"
            for o,r in vs: t+=("vmov.f32 s14, s17\n" if r is None else f"vldr s14, [sp, #{r}]\n")+f"vmul.f32 s14, s14, s15\nvstr s13, [r6, #{o+4}]\nvstr s14, [r6, #{o+8}]\n"
            p.put(fin,f"b #{p.add(t+f'bne #{ini}'+chr(10)+f'b #{fin+4}'+chr(10)+'cero:'+chr(10)+'.word 0')}")
    # mismo fallo (Y y Z de la cuenta anterior) en otros efectos. El resultado bueno ya esta en el vector de trabajo: se lee de ahi
    if 'sinefy' not in sys.argv:
        for q,vj,nv in ((0x235aa4,0xe5923000,'ldr r3, [fp, #0x24]'),(0x235ab0,0xe5993000,'ldr r3, [fp, #0x28]'),(0x235c50,0xe5933000,'ldr r3, [r4, #0xa4]'),(0x235c58,0xe5993000,'ldr r3, [r4, #0xa8]'),   # destellos de rayos
            (0x236bb0,0xe5923000,'ldr r3, [r6, #0xc4]'),(0x236bbc,0xe5933000,'ldr r3, [r6, #0xc8]'),(0x236ca4,0xe5933000,'ldr r3, [r6, #0xa4]'),(0x236cb0,0xe5933000,'ldr r3, [r6, #0xa8]'),(0x236da4,0xe5933000,'ldr r3, [r6, #0xa4]'),(0x236db0,0xe5933000,'ldr r3, [r6, #0xa8]')):
            assert w(q)==vj,hex(q); p.put(q,nv)
        assert w(0x235b08)==0xe5933000 and w(0x235b14)==0xe5993000
        t=''.join(f'vldr s15, [r4, #{0xc0+o}]\nvldr s13, [r7, #4]\nvldr s12, [r4, #{0xa0+o}]\nvmla.f32 s15, s12, s13\nvldr s12, [r4, #{0xb0+o}]\nvmla.f32 s15, s12, s14\n'+f for o,f in((4,'vmov r3, s15\n'),(8,f'b #{0x235b0c}\n')))
        p.put(0x235b08,f'b #{p.add(t)}'); p.put(0x235b14,'vmov r3, s15')
        # brillos de luces: la altura en pantalla salia del brillo anterior
        assert w(0x24b67c)==0xedd27a00 and w(0x24b68c)==0xe593e000 and w(0x24b790)==0x939158
        p.put(0x24b67c,f'ldr r4, [pc, #{0x24b790-0x24b684}]\nvldr s15, [r4, #4]\nldr lr, [r4, #8]'); p.put(0x24b68c,'nop')
        assert w(0x24b7a4)==0xe59b3000 and w(0x24b7b4)==0xe59a3000 and w(0x24b7b0)==0xe59f91a0
        p.put(0x24b7a4,'ldr sb, [pc, #0x1ac]\nldr sl, [pc, #0x1a4]\nldr r3, [sb, #0xa4]\nstr r3, [sp, #0x34]\nldr r3, [sb, #0xa8]')
    if 'arolog' in sys.argv: # solo pruebas: radios y paso del ultimo disco, por numero de radios
        assert w(0x23e674)==0xe59d5014
        p.put(0x23e674,"b #%d"%p.add("""ldr r5, [sp, #0x14]
ldr r2, dz
and r3, sl, #63
add r2, r2, r3, lsl #4
str r3, [r2]
vstr s17, [r2, #4]
ldr r3, [r6, #-0x3c]
str r3, [r2, #8]
b #0x23e678
dz:
.word 0x97c000
"""))
    if 'fanlog' in sys.argv:  # solo pruebas: anota los abanicos 2D
        FL=p.modulo('depura','f.c',LOGF=0x10ab70,plano=0x105dc8)
        for a in(0x1063cc,0x106378): p.put(a,f"bl #{FL['dosd']}")
    if 'inmlog' in sys.argv:  # solo pruebas: anota los dibujos inmediatos
        IL=p.modulo('depura','i.c',LOGF=0x10ab70,lista=0x481b08,indices=0x104628)
        p.put(0x107618,f"bl #{IL['uno']}"); p.put(0x1075b4,f"bl #{IL['dos']}"); p.put(0x107650,f"bl #{IL['dos']}")
    # camara de mazmorra pegada a una pared: se ve el personaje entero y el camino
    if 'sinpicado' not in sys.argv:
        VC=p.modulo('camara','v.c',defs=('-DSB=.292f','-DCB=.956f','-DMIN=105.f','-DABRE=.3f','-DSUBE=.2f'),marco=0x47cba4); assert w(0x101778)>>24==0xeb; p.put(0x101778,f"bl #{VC['vista']}")
        assert w(0x2a40c4)>>24==0xba; p.put(0x2a40c4,f'b #{0x2a44e0}') # el juego escondia al protagonista con la camara encima: ya no hace falta
    # particulas (chispas, humo, signos): el port las descartaba
    if 'sinchispa' not in sys.argv:
        CH=p.modulo('chispa','c.c',defs=('-DDIARIO',) if 'chispalog' in sys.argv else (),crudo=0x107100,LOGF=0x10ab70,inicia=0x1074c8,pinta=0x107588,acaba=0x107568)
        p.put(0x377308,f"b #{CH['tanque']}")
    if 'cartas' in sys.argv: # solo pruebas: anota como se pintan las cartas del barajado
        DC=p.modulo('depura','d.c',LOGF=0x10ab70,pinta=0x107588,anima=0x2da280); p.put(0x160c38,f"bl #{DC['entra']}")
        for a in(0x2dadb8,0x2dae34,0x2daf30,0x2dafdc): p.put(a,f"bl #{DC['testigo']}")
    # ningun valor imposible (nan, infinito o >131072) llega a la GPU en las matrices: el chip real se traba con eso
    if 1:
        LIM=0x98e518; lmsg=p.data(b'GPUFIX matriz mala: c%lu\0')
        LO=p.add(f"""
 push {{r0-r2, r4-r8, lr}}
 add ip, r1, r2, lsl #2
 mov r7, #0x90000000
lp3:
 cmp r1, ip
 bhs fin3
 ldmia r1!, {{r3, r4, r5, r6}}
 cmp r7, r3, lsl #1
 cmphi r7, r4, lsl #1
 cmphi r7, r5, lsl #1
 cmphi r7, r6, lsl #1
 bhi lp3
 mov r3, #0
 mov r4, #0
 mov r5, #0
 mov r6, #0
 stmdb r1, {{r3, r4, r5, r6}}
 {M('r8',LIM)}
 ldr r3, [r8]
 add r4, r3, #1
 str r4, [r8]
 cmp r3, #0
 bne lp3
 push {{r1, ip}}
 {M('r0',0x988c34)}
 sub r1, r1, r0
 lsr r1, r1, #4
 sub r1, r1, #1
 {M('r0',lmsg)}
 bl #{LOG}
 pop {{r1, ip}}
 b lp3
fin3:
 pop {{r0-r2, r4-r8, lr}}
 b #{0x4861d0}
""")
        if 'sinlimpia' not in sys.argv: p.put(0x4833a0,f'bl #{LO}')
        # reinicio completo de la GPU: guarda pantallas, reinicia, repite la inicializacion normal y repone las pantallas
        GO=p.add(f"""
 push {{r4-r8, lr}}
 sub sp, sp, #0x120
 mov r6, #0
 {M('r7',rd)}
g1:
 bl g3
 cmp r6, #0
 bne g2
 mrc p15, #0, r5, c13, c0, #3
 mov r3, #0x1b0000
 str r3, [r5, #0x80]
 {M('r0',GSPH)}
 ldr r0, [r0]
 bl #{SVC}
 bl #{0x48c0c8}
 add r7, r7, #{wr-rd}
 mov r6, #1
 b g1
g2:
 add sp, sp, #0x120
 pop {{r4-r8, pc}}
g3:
 push {{r8, lr}}
 {M('r4',0x400400)}
 add r5, sp, #8
g4:
 mov r0, r4
 mov r1, r5
 mov r2, #0x50
 blx r7
 add r0, r4, #0x5c
 add r1, r5, #0x5c
 mov r2, #24
 blx r7
 add r0, r4, #0x90
 add r1, r5, #0x80
 mov r2, #12
 blx r7
 add r4, r4, #0x100
 add r5, r5, #0x90
 tst r4, #0x200
 beq g4
 pop {{r8, pc}}
""")
    # toda la memoria que pide el juego sale limpia (la PS2 la entregaba casi siempre en cero): evita tintes y poses basura al azar
    if 'sinlimpiar' not in sys.argv:
        VAL=next((int(x[7:],16) for x in sys.argv if x.startswith('veneno=')),0)
        MO=p.add(f"""
 push {{r4, lr}}
 mov r4, r1
 bl #{0x49e148}
 cmp r0, #0
 popeq {{r4, pc}}
 mov r2, r4
 mov r1, #{VAL}
 pop {{r4, lr}}
 b #{0x49a2c8}
"""); p.put(0x10b698,f'bl #{MO}')
        VL=next((int(x[8:],16) for x in sys.argv if x.startswith('veneno2=')),None)
        if VL is not None:
            MV=p.add(f"""
 push {{r4, lr}}
 mov r4, r0
 mov r1, #0x80
 bl #{0x4837fc}
 cmp r0, #0
 popeq {{r4, pc}}
 mov r2, r4
 mov r1, #{VL}
 pop {{r4, lr}}
 b #{0x49a2c8}
"""); p.put(0x483930,f'b #{MV}')
    # textura de luz (rampa): se guarda una copia limpia y se repone cada 32 cuadros; si algo la piso, lo anota
    if 'sinrampa' not in sys.argv:
        RT=0x93c16c; RS=0x98e510; rmsg=p.data(b'GPUFIX textura de luz pisada %lx\0')
        RM=p.add(f"""
 push {{r4, lr}}
 mov r0, #0x1800
r1l:
 subs r0, r0, #4
 bmi igual
 ldr r1, [r5, r0]
 ldr r2, [r7, r0]
 cmp r1, r2
 beq r1l
 ldr r3, [r4, #4]
 add r1, r3, #1
 str r1, [r4, #4]
 cmp r3, #8
 bhs igual
 mov r1, r0
 {M('r0',rmsg)}
 bl #{LOG}
igual:
 mov r0, r7
 mov r1, r5
 mov r2, #0x1800
 bl #{0x4953c8}
 {M('r0',RT)}
 pop {{r4, lr}}
 b #{0x4830b4}
""")
        mala=f"""
 mov r3, #0x1800
q1:
 ldrb r2, [r1]
 cmp r2, #120
 movhi r2, #250
 strb r2, [r1], #3
 subs r3, r3, #3
 bhi q1
 {M('r0',RT)}
 bl #{0x4830b4}
 b fin""" if 'rampamala' in sys.argv else ' b fin'
        RA=p.add(f"""
 push {{r4-r8, lr}}
 bl #{0x482858}
 mov r6, r0
 {M('r4',RS)}
 ldr r5, [r4]
 {M('r7',RT)}
 ldr r7, [r7]
 cmp r5, #0
 bne hay
 mov r0, #0x1800
 bl #{0x10b680}
 str r0, [r4]
 cmp r0, #0
 beq fin
 mov r1, r7
 mov r2, #0x1800
 bl #{0x4953c8}
 add r1, r7, #1
 {mala}
hay:
 {'b fin' if 'rampamala' in sys.argv else ''}
 {M('r1',0x939048)}
 ldr r1, [r1]
 tst r1, #31
 bleq #{RM}
fin:
 mov r0, r6
 pop {{r4-r8, pc}}
""")
        p.put(0x1023ac,f'bl #{RA}')
    # tiendas en modo ampliado: cada grupo de piezas a su borde; la lista queda al centro; sin la fecha encima del dinero
    if 'sintienda' not in sys.argv:
        zona=lambda t: p.add(t)
        ids=set(range(0,25))|set(range(37,47))|{64,65,66,67,82,86,87,88,89}; bm=[sum(1<<(i&31) for i in ids if i>>5==k) for k in range(3)]
        T1=zona(f"""
 ldr ip, modo
 ldr ip, [ip]
 cmp ip, #0
 beq fin
 vmov s7, r2
 lsr r2, r2, #5
 adr ip, mapa
 ldr ip, [ip, r2, lsl #2]
 vmov r2, s7
 ror ip, ip, r2
 tst ip, #1
 beq fin
 vldr s6, medio
 vsub.f32 s7, s0, s6
 vadd.f32 s7, s7, s7
 vldr s6, tope
 vcmpe.f32 s7, s6
 vmrs apsr_nzcv, fpscr
 vmovgt.f32 s7, s6
 vneg.f32 s6, s6
 vcmpe.f32 s7, s6
 vmrs apsr_nzcv, fpscr
 vmovlt.f32 s7, s6
 vadd.f32 s0, s0, s7
fin:
 b #{0x32ce24}
modo:
 .word 0x939054
mapa:
 .word {bm[0]}
 .word {bm[1]}
 .word {bm[2]}
medio:
 .word 0x43878000
tope:
 .word 0x42a00000
"""); p.put(0x1e3b20,f'bl #{T1}')
        T2=zona(f"""
 ldr ip, modo
 ldr ip, [ip]
 cmp ip, #0
 beq fin
 vldr s6, tope
 cmp r2, #2
 bls der
 sub ip, r2, #104
 cmp ip, #6
 bhi otro
 vldr s7, abajo
 vcmpe.f32 s1, s7
 vmrs apsr_nzcv, fpscr
 blt fin
der:
 vadd.f32 s0, s0, s6
 b fin
otro:
 sub ip, r2, #77
 cmp ip, #6
 vsubls.f32 s0, s0, s6
fin:
 b #{0x32ce24}
modo:
 .word 0x939054
abajo:
 .word 0x43c80000
tope:
 .word 0x42a00000
"""); p.put(0x1ee614,f'bl #{T2}')
        F=0x1a0158; w0=struct.unpack_from('<I',p.code,F-B)[0]; assert w0>>24==0xea; d=F+8+((w0&0xffffff)<<2 if not w0&0x800000 else ((w0&0xffffff)-0x1000000)<<2)
        p.put(F,f"b #{zona(f"""
 ldr ip, sec
 ldr ip, [ip]
 cmp ip, #0
 beq sigue
 ldr ip, [ip, #0x38]
 cmp ip, #0
 beq sigue
 ldr ip, [ip, #4]
 sub ip, ip, #0x16
 cmp ip, #2
 bxls lr
sigue:
 b #{d}
sec:
 .word 0x764298
""")}")
    if 'singancho' not in sys.argv: p.put(0x109698,f"bl #{SY['tramp']}"); p.put(0x109824,f"bl #{SY['dibuja']}\nb #{0x10a48c}"); p.put(0x10a0f8,f"bl #{SY['prepara']}")
if 'trazamsg' in sys.argv:
    p.put(0x277638,'ldr r1, [sp, #0x144]')   # quien abre el dialogo
    a=p.add(f"""
 push {{r0, r1, r2, r3, ip, lr}}
 mov r1, r0
 mov r2, lr
 adr r0, t
 bl #{0x10ab70}
 pop {{r0, r1, r2, r3, ip, lr}}
 subs r3, r0, #0
 b #{0x277b5c}
t:
 .asciz "CIERRA %d desde %x"
 .align 2
"""); p.put(0x277b58,f'b #{a}')
# al saltar en medio de una escena, la anterior seguia viva (dialogos encimados, modelos y memoria): se termina con su propio cierre
# (la limpieza de lo que queda vivo al saltar esta en abajo/b.c: limpia)
# (y a que el lugar acabe de cargar: 0x7642e4=1 apaga el dibujo; si se interrumpia quedaba apagado y el combate se atascaba. Tope 240 cuadros)
# (y a que terminen de cargar los personajes y enemigos, 0x922be0 +0x30c: si se cancelaban, el combate usaba modelos vacios: cuelgue)
# un salto espera a que termine el cambio de escena que ya esta en marcha (antes se pisaban: sequence.c:255)
if 'sincierre' not in sys.argv:
    a=p.add(f"""
 ldr r0, k1
 ldr r0, [r0]
 cmp r0, #0
 ldrne r0, [r0, #0x38]
 cmpne r0, #0
 beq q1
 ldr r0, [r0]
 tst r0, #1
 movne r0, #0
 bxne lr
q1:
 push {{r1, r2}}
 ldr r0, k2
 ldr r0, [r0]
 cmp r0, #1
 beq q4
 ldr r1, k4
 mov r2, #12
q5:
 ldr r0, [r1], #4
q6:
 cmp r0, #0
 beq q7
 push {{r3}}
 ldr r3, [r0, #0x30c]
 cmp r3, #0
 pop {{r3}}
 movne r0, #1
 bne q4
 ldr r0, [r0, #0x308]
 b q6
q7:
 subs r2, r2, #1
 bne q5
q4:
 ldr r1, k3
 ldr r2, [r1]
 cmp r0, #1
 movne r2, #0
 addeq r2, r2, #1
 str r2, [r1]
 bne q2
 cmp r2, #240
 popls {{r1, r2}}
 movls r0, #0
 bxls lr
q2:
 pop {{r1, r2}}
 b #{0x2ba7fc}
k1: .word 0x764298
k2: .word 0x7642e4
k3: .word 0x98ec20
k4: .word 0x922be0
"""); assert w(0x109c4c)>>24==0xeb; p.put(0x109c4c,f'bl #{a}')
    assert w(0x10a574)>>24==0xeb; p.put(0x10a574,f'bl #{a}')
# punteros vacios que la PS2 toleraba (leia ceros) y la 3DS no: al cerrar un piso o una pelea
if 'sinvacios' not in sys.argv:
    for F,cu in ((0x14138c," cmp r0, #0x1000\n movlo r0, #0\n bxlo lr\n"),   # retrato de pelea cuyo dueño ya se libero
                 (0x29527c," ldr r3, k\n ldr r3, [r3]\n cmp r3, #0\n ldrne r3, [r3, #0x220]\n cmp r3, #0\n moveq r0, #0\n bxeq lr\n"),  # IA de los compañeros sin protagonista
                 (0x219b8c," cmp r0, #0x100000\n movlo r0, #0\n bxlo lr\n lsr r3, r0, #26\n cmp r3, #3\n movls r3, #12\n cmp r3, #12\n movne r0, #0\n bxne lr\n")):   # texto de una escena ya cerrada
        p.put(F,f"b #{p.add(cu+f' .word {w(F)}'+chr(10)+f' b #{F+4}'+chr(10)+'k: .word 0x7efa04')}")
# pasar de pagina en un dialogo cuyo texto ya se libero (saltar en plena pelea): si la pagina no apunta a memoria del juego, no se toca nada y la ventana se cierra sola despues
if 'sinpagina' not in sys.argv:
    p.put(0x278738,f"""b #{p.add(f"""
 ldr r2, [r0, #0x1c]
 cmp r2, #0x100000
 bxlo lr
 lsr r3, r2, #26
 cmp r3, #3
 movls r3, #12
 cmp r3, #12
 bxne lr
 ldrsh r1, [r0, #0x2c]
 ldrsh r3, [r2, #0x18]
 cmp r1, #0
 bxlt lr
 cmp r1, r3
 bxge lr
 add r2, r2, r1, lsl #2
 ldr r2, [r2, #0x1c]
 cmp r2, #0x100000
 bxlo lr
 lsr r3, r2, #26
 cmp r3, #3
 movls r3, #12
 cmp r3, #12
 bxne lr
 .word {w(0x278738)}
 b #{0x27873c}
""")}""")
# elegir objetivo: el marco de TV recorta por profundidad; al terminar de abrirse usaba un tamaño sin asignar (0) y tapaba el anillo, la vida del enemigo y sus marcas
if 'sinmarco' not in sys.argv:
    assert w(0x14d198)>>24==0x5a and w(0x14d258)>>24==0xea
    p.put(0x14d198,f"bpl #{0x14d1c0}")  # ya abierto: no dibujarlo (dejaba una profundidad que tapaba el cursor)
    p.put(0x14d258,f"""b #{p.add(f"""
 bmi fin
 mov ip, #0
 vmov s16, ip
fin:
 b #{0x14d1b0}
""")}""")
    # marco abierto del todo: el hueco no debe dejar profundidad (tapaba media parte del anillo del cursor)
    assert w(0x14a74c)>>16==0xed9f
    p.put(0x14a74c,f"""bl #{p.add("""
 vldr s2, cien
 vldr s0, dos
 vcmpe.f32 s16, s0
 vmrs apsr_nzcv, fpscr
 vldrge s2, fondo
 bx lr
cien:
 .float 100.0
fondo:
 .float 65535.0
dos:
 .float 2.0
""")}""")
# barajado: al sacar la carta de una Persona nueva, preguntar si se queda con ella (No: la carta se va y no se entrega nada)
if 'sinquedar' not in sys.argv:
    assert w(0x166590)==0xe1a00005 and w(0x166598)>>24==0xeb and w(0x166490)==0xe3540008 and w(0x166494)>>24==0x8a
    def _msj(t):  # mensaje propio con la misma forma que los del juego: nombre 24, paginas, quien habla (nadie), texto
        NOM=bytes.fromhex('f2010201f2440101f2010101')
        b=bytes.fromhex('f205fffff141')+t.replace(b'\xbf',b'\x80\xed').replace(b'@',NOM)+b'\0'; b+=bytes(-len(b)%4)
        d=lambda x: '.byte '+','.join(map(str,x))
        T=p.add(d(b)); return p.add(d(b'QUEDAR'.ljust(24,b'\0')+b'\x01\x00\xff\xff')+f'\n.word {T}')
    M1=_msj('> ¿Quieres quedarte con\n@?\n'.encode('latin1')); M2=_msj(b'> Dejaste ir a @.\n\xf1\x21')
    DI=p.add(f"""
 push {{r4, r5, r6, lr}}
 ldr r2, ven
 ldr r2, [r2]
 ldr r3, tab
 ldr r2, [r3, r2, lsl #5]
 ldr r2, [r2, #4]
 add r2, r2, r0, lsl #3
 add r4, r2, #0x24
 ldr r5, [r4]
 str r1, [r4]
 bl #{0x2e1e28}
 str r5, [r4]
 pop {{r4, r5, r6, pc}}
ven:
 .word 0x882f60
tab:
 .word 0x881808
""")
    PRE=p.add(f"""
 push {{r4, r5, r6, lr}}
 mov r4, r0
 mov r5, r1
 mov r0, r5
 bl #{0x2d1fac}
 cmp r0, #0
 bne sigue
 mov r0, r5
 bl #{0x2d1084}
 mov r1, r0
 mov r0, #0
 bl #{0x2e12b8}
 ldr r1, m1
 mov r0, #4
 bl #{DI}
 mov r0, #5
 bl #{0x2e1f8c}
 mov r0, #0
 bl #{0x2e109c}
 bl #{0x2e1470}
 mov r0, #9
 pop {{r4, r5, r6, pc}}
sigue:
 mov r0, r4
 mov r1, r5
 pop {{r4, r5, r6, lr}}
 b #{0x33ee74}
m1:
 .word {M1}
""")
    p.put(0x166598,f'bl #{PRE}')
    p.put(0x166494,f"""bhi #{p.add(f"""
 cmp r4, #9
 bne #{0x1665e4}
 mov r0, #1
 bl #{0x2e223c}
 bl #{0x2e1220}
 cmp r0, #0
 bne #{0x1664b8}
 bl #{0x2e10fc}
 mov r4, r0
 mov r0, #1
 bl #{0x2e110c}
 cmp r4, #0
 bne no
 mov r0, r5
 ldrh r1, [r5, #0x10]
 bl #{0x33ee74}
 str r0, [r5, #8]
 b #{0x1664b8}
no:
 ldrh r0, [r5, #0x10]
 bl #{0x2d1084}
 mov r1, r0
 mov r0, #0
 bl #{0x2e12b8}
 ldr r1, m2
 mov r0, #6
 bl #{DI}
 mov r0, #6
 str r0, [r5, #8]
 b #{0x1664b8}
m2:
 .word {M2}
""")}""")
if 'cartapersona' in sys.argv:  # solo pruebas: toda carta es de Persona (la 25)
    p.put(0x166004,'mov r4, #0'); p.put(0x166008,'mov r6, #25')
# choque con los enemigos del piso (0x2a1034): el compilador dejo sin final el bucle de la segunda lista (0x7e8040, 8 enemigos):
# tras el primero la funcion se salia y ejecutaba sus constantes. Era EL cuelgue de las mazmorras, tambien jugando normal.
if 'sinbucle' not in sys.argv:
    p.put(0x2a16d0,f"""b #{p.add(f"""
 add r6, r4, #0x20
otro:
 ldr r3, [r6], #4
 cmp r3, #0
 beq fin
 ldr r0, [r3, #0x164]
 cmp r0, #0
 beq sig
 bl #{0x267ed0}
 ldr r1, k
 add r2, sp, #0x58
 bl #{0x2f1880}
sig:
 add r3, r4, #0x40
 cmp r6, r3
 blo otro
fin:
 b #{0x2a12fc}
k: .word 0x29fea4
""")}""")
# copiar y borrar memoria de 32 en 32 bytes (era de 16 en 16 y palabra a palabra: ~11 % de la CPU). Solo bloques alineados; el resto sigue por el codigo original
if 'sinrapido' not in sys.argv:
    p.put(0x4953c8,f"""b #{p.add(f"""
 cmp r2, #32
 blo viejo
 orr r3, r0, r1
 tst r3, #3
 bne viejo
 push {{r0, r4, r5, r6, r7, r8, r9, r10}}
 sub r2, r2, #32
sigue:
 pld [r1, #64]
 ldmia r1!, {{r3, r4, r5, r6, r7, r8, r9, r10}}
 subs r2, r2, #32
 stmia r0!, {{r3, r4, r5, r6, r7, r8, r9, r10}}
 bhs sigue
 add r2, r2, #32
palabra:
 subs r2, r2, #4
 ldrhs r3, [r1], #4
 strhs r3, [r0], #4
 bhi palabra
 beq fin
 adds r2, r2, #4
 beq fin
byte:
 ldrb r3, [r1], #1
 subs r2, r2, #1
 strb r3, [r0], #1
 bne byte
fin:
 pop {{r0, r4, r5, r6, r7, r8, r9, r10}}
 bx lr
viejo:
 cmp r2, #3
 b #{0x4953cc}
""")}""")
    p.put(0x49a2c8,f"""b #{p.add(f"""
 cmp r2, #32
 blo viejo
 tst r0, #3
 bne viejo
 push {{r0, r4, r5, r6, r7, r8, r9, r10}}
 and r3, r1, #255
 orr r3, r3, r3, lsl #8
 orr r3, r3, r3, lsl #16
 mov r4, r3
 mov r5, r3
 mov r6, r3
 mov r7, r3
 mov r8, r3
 mov r9, r3
 mov r10, r3
 sub r2, r2, #32
sigue:
 subs r2, r2, #32
 stmia r0!, {{r3, r4, r5, r6, r7, r8, r9, r10}}
 bhs sigue
 add r2, r2, #32
palabra:
 subs r2, r2, #4
 strhs r3, [r0], #4
 bhi palabra
 beq fin
 adds r2, r2, #4
 beq fin
byte:
 subs r2, r2, #1
 strb r3, [r0], #1
 bne byte
fin:
 pop {{r0, r4, r5, r6, r7, r8, r9, r10}}
 bx lr
viejo:
 tst r0, #3
 b #{0x49a2cc}
""")}""")
# una lectura fallida de la SD se daba por buena: hasta 20 intentos con 50 ms de espera, y queda en el registro
if 'sinreintento' not in sys.argv:
    t=p.add('.asciz "SD: fallo al leer el sector %lu, intento %lu"') if 0 else None
    p.put(0x10135c,f"""bl #{p.add(f"""
 push {{r4, r5, r6, r7, r8, lr}}
 mov r4, r0
 mov r5, r1
 mov r6, r2
 mov r7, r3
 mov r8, #0
otra:
 mov r0, r4
 mov r1, r5
 mov r2, r6
 mov r3, r7
 bl #{0x100f20}
 {chr(10).join(('tst r5, #7',' mvneq r1, #0',' movne r1, #0')) if 'fallosd' in sys.argv else ''}
 {'cmp r8, #2' if 'fallosd' in sys.argv else ''}
 {'orrlo r0, r0, r1' if 'fallosd' in sys.argv else ''}
 cmp r0, #0
 popeq {{r4, r5, r6, r7, r8, pc}}
 add r8, r8, #1
 cmp r8, #20
 pophs {{r4, r5, r6, r7, r8, pc}}
 mov r2, r8
 mov r1, r5
 adr r0, texto
 bl #{0x10ab70}
 ldr r0, espera
 mov r1, #0
 bl #{0x48eccc}
 b otra
espera: .word 50000000
texto: .asciz "SD: fallo al leer el sector %lu, intento %lu\\n"
 .balign 4
""")}""")
# pelea al estilo de "Persona 4.5 Retaped": perilla con botones directos en lugar de la rueda de ordenes, su franja y su ayuda
if 'sinpelea5' not in sys.argv:
    LA=p.archivo('pelea','pelea_es.lz' if 'es' in sys.argv else 'pelea_en.lz')
    LM=p.archivo('pelea','menu_es.lz' if 'es' in sys.argv else 'menu_en.lz')
    PE=p.modulo('pelea','h.c',LZ=LA,LM=LM,teclas=0x48dcc0,mueve=0x14864c,permite=0x1719c0,lineal=0x483930,limpia=0x48d4c4,dos_d=0x14653c,
        costo=0x2c5bb8,sirve=0x2c5e64,elem=0x2c4f4c,afin=0x2cb3e0,sabido=0x171b3c,ficha=0x2d1d60,turno=0x11fbb8,marco0=0x149c30,mascara0=0x14a6bc,nieve0=0x14a7a4,aplana=0x16d5e4,avisa0=0x324e9c,vidamax=0x2c5430,spmax=0x2c57f4,nombre=0x17dc2c,corto=0x17dc7c,grupo=0x21ec98,marca0=0x321e68,bl0=0x15a4d0,bl1=0x15a034,bl2=0x1596f0,bl3=0x159b24,cara_a=0x327914,cara_b=0x327cb8,cara_c=0x326560)
    for F,fn,w0 in ((0x14aba4,'perilla',0xe92d4ff0),(0x1472e8,'sinfranja',0xe52de004),(0x14c88c,'habil1',0xe92d41f0),(0x14bd8c,'habil2',0xe1d1c0b2),(0x14caa4,'habil1',0xe92d41f0),(0x14beb0,'habil2',0xe1d130b2)):
        assert w(F)==w0; p.put(F,"b #%d"%p.add(f"push {{r0, r1, r2, r3, r4, lr}}\nbl #{PE[fn]}\ncmp r0, #0\npop {{r0, r1, r2, r3, r4, lr}}\nbxne lr\n.word {w0}\nb #{F+4}"))
    for F,fn,t in ((0x1108b8,'botones',0x48dcc0),(0x148a70,'elige',0x14864c),(0x328204,'cara1',0x327914),(0x32822c,'cara2',0x327cb8),(0x32826c,'cara3',0x326560),(0x32809c,'noche',0x14653c),
                   (0x14d054,'marco',0x149c30),(0x14d0ec,'eco',0x149c30),(0x14d1bc,'mascara',0x14a6bc),(0x14d270,'nieve',0x14a7a4),
                   (0x325778,'aviso',0x324e9c),(0x321f44,'blanco0',0x15a4d0),(0x321f5c,'blanco1',0x15a034),(0x321f74,'blanco2',0x1596f0),(0x321f8c,'blanco3',0x159b24)):
        assert w(F)==0xeb000000|((t-F-8)>>2&0xffffff); p.put(F,f"bl #{PE[fn]}")
    assert w(0x14d988)==0xeb000000|((0x321e68-0x14d988-8)>>2&0xffffff) and w(0x328570)==0xe92d4ff0
    p.put(0x14d988,"bl #%d"%p.add(f"mov r3, r4\nb #{PE['marca']}"))   # objetivo: r4 = la seleccion
    p.put(0x328570,"b #%d"%p.add(f"push {{r0, r1, r4, lr}}\nbl #{PE['placa_ini']}\nldr r0, [sp]\nldr r1, [sp, #4]\nbl sigue\nbl #{PE['placa_fin']}\npop {{r0, r1, r4, pc}}\nsigue:\n.word 0xe92d4ff0\nb #{0x328574}"))
    assert w(0x326990)==0xe3a050ff   # vida y SP del juego: fuera mientras las caras van en fila
    p.put(0x326990,"b #%d"%p.add(f"ldr r5, af2\nldr r5, [r5]\ncmp r5, #0\nbne #{0x326cac}\nmov r5, #0xff\nb #{0x326994}\naf2:\n.word 0x98ec70"))
    # punto de paso de todo dibujo plano: escala y corrimiento mientras 0x98ec70 no sea 0 (caras del grupo)
    assert [w(0x101488+4*k) for k in range(5)]==[0xedc37a00,0xe5922014,0xe3520000,0xe5902004,0xe5832004]
    p.put(0x101488,"b #%d"%p.add(f"""
 ldr r1, af
 ldr ip, [r1]
 cmp ip, #0
 bne si
 vstr s15, [r3]
 ldr r2, [r2, #0x14]
 cmp r2, #0
 ldr r2, [r0, #4]
 str r2, [r3, #4]
 b #{0x10149c}
si:
 vldr s14, [r1, #4]
 vldr s13, [r1, #8]
 vmla.f32 s13, s15, s14
 vstr s13, [r3]
 vldr s15, [r0, #4]
 vldr s14, [r1, #12]
 vldr s13, [r1, #16]
 vmla.f32 s13, s15, s14
 vstr s13, [r3, #4]
 ldr r2, [r2, #0x14]
 cmp r2, #0
 b #{0x10149c}
af:
 .word 0x98ec70
"""))
# pantalla de abajo rediseñada entera (HOY / MAPA / WIKI / SALTOS / AJUSTES); si faltan sus archivos queda la anterior
if 'sinnueva' not in sys.argv and 'sinabajo' not in sys.argv:
    PN=p.modulo('abajo','b.c',defs=tuple(d for f,d in(('mapatodo','-DTODO'),('trazatar','-DTRAZA')) if f in sys.argv),registra=0x10ab70,olvidapisos=0x26ebec,lineal=0x483930,lineal_libre=0x483994,hay=0x2918e4,mata=0x291b90,cierraven=0x277b58,borrara=0x1aa2ac,sprintf_=0x4a637c,arcano=0x1905f0,pronos=0x3141c8,abre=0x495b00,cierra=0x4a223c,salta=0x4a0f70,lee=0x4958dc,graba=FWRITE,pide=0x10b680,copia=0x4953c8,vacia=0x48d4c4,pantalla=0x485734,toque=0x48dce0,suena=0x307f8c,hid=0x48da28,teclas=0x48dcc0)
    a=p.add(f"push {{r0, r1, r2, r3, ip, lr}}\nbl #{PN['pisosal']}\npop {{r0, r1, r2, r3, ip, lr}}\n.word {w(0x26f138)}\nb #{0x26f13c}"); p.put(0x26f138,f"b #{a}")   # antes de elegir el mapa del piso
    if 'sincierre' not in sys.argv:
        a=p.add(f"""
 push {{r4, lr}}
 bl #{PN['limpia']}
 pop {{r4, lr}}
 b #{0x32d080}
"""); p.put(0x109d24,f'bl #{a}')
    assert w(0x109550)==0xe3a03000
    a=p.add(f"""
 bl #{PN['bdibuja']}
 cmp r0, #0
 bne #{0x109460}
 mov r3, #0
 b #{0x109554}
"""); p.put(0x109550,f'b #{a}')
    a=p.add(f"""
 push {{r0, r1, r4, lr}}
 bl #{PN['btoca']}
 cmp r0, #0
 pop {{r0, r1, r4, lr}}
 bxne lr
 mov ip, #1
 b #{0x108fc0}
"""); assert w(0x108fbc)==0xe3a0c001; p.put(0x108fbc,f'b #{a}')
    a=p.add(f"""
 push {{r4, lr}}
 bl #{PN['bpaso']}
 pop {{r4, lr}}
 push {{r4, r5, r6, r7, r8, sb, sl, fp, lr}}
 b #{0x10924c}
"""); p.put(0x109248,f'b #{a}')
    if 'hd' in sys.argv and 'sinsuave' not in sys.argv:
        a=p.add(f"push {{r1, r2, r3, lr}}\nbl #{PN['suave']}\npop {{r1, r2, r3, pc}}"); p.put(0x101e7c,f'bl #{a}')
elif 'sinwiki' not in sys.argv and 'sinabajo' not in sys.argv:  # wiki en la pestana de los saltos (version anterior)
    WK=p.modulo('wiki','w.c',defs=(f"-DLISTA={hex(SY['T_AR'])}",),texto=0x1089f4,ancho=0x108988,caja=0x108c6c,sprintf_=0x4a637c,arcano=0x1905f0,lista=SY['lista'],abre=0x495b00,cierra=0x4a223c,salta=0x4a0f70,lee=0x4958dc,graba=FWRITE,pide=0x10b680,copia=0x4953c8,vacia=0x48d4c4,pantalla=0x485734)
    i=w(0x4b0484)-RO; assert p.dat[i:i+7]==b'SALTOS\0'; p.dat[i:i+7]=b'WIKI\0\0\0'
    a=p.add(f"""
 {M('r3',0x98ed10)}
 ldr r3, [r3]
 cmp r3, #0
 bne #{0x10a688}
 bl #{WK['wdibuja']}
 b #{0x10a48c}
"""); p.put(0x10a2c8,f'beq #{a}')
    a=p.add(f"""
 push {{r0, r1, r4, lr}}
 bl #{WK['wtoca']}
 cmp r0, #0
 pop {{r0, r1, r4, lr}}
 bxne lr
 mov ip, #1
 b #{0x108fc0}
"""); assert w(0x108fbc)==0xe3a0c001; p.put(0x108fbc,f'b #{a}')
    a=p.add(f"""
 push {{r4, lr}}
 bl #{WK['wpaso']}
 pop {{r4, lr}}
 push {{r4, r5, r6, r7, r8, sb, sl, fp, lr}}
 b #{0x10924c}
"""); p.put(0x109248,f'b #{a}')
if 'lote' in sys.argv:  # prueba: con [0x98ec30]!=0 anota en [0x98ec34] (min, max, textura, tipo<<16|vertices, y0, quien llama) de cada grupo 2D
    ga=lambda q: p.add(f"""
 {q}
 push {{r3, r7, r8}}
 ldr ip, t
 ldr r3, [ip]
 cmp r3, #0
 beq f
 ldr r8, [ip, #4]
 ldr r7, [ip, #8]
 cmp r7, #2000
 bge f
 add r3, r7, #1
 str r3, [ip, #8]
 add r8, r8, r7, lsl #5
 vldr s13, gr
 vneg.f32 s14, s13
 mov r3, #0
v1:
 cmp r3, r5
 bge v2
 cmp r2, #0
 moveq ip, r3
 addne ip, r2, r3, lsl #1
 ldrhne ip, [ip]
 add ip, r1, ip, lsl #6
 vldr s15, [ip]
 vcmpe.f32 s15, s13
 vmrs apsr_nzcv, fpscr
 vmovlt.f32 s13, s15
 vcmpe.f32 s15, s14
 vmrs apsr_nzcv, fpscr
 vmovgt.f32 s14, s15
 add r3, r3, #1
 b v1
gr: .word 0x4e6e6b28
v2:
 vstr s13, [r8]
 vstr s14, [r8, #4]
 vldr s15, [r1, #0x20]
 vldr s14, [r1, #0x24]
 vldr s13, [r1, #0x28]
 ldr r3, [r6, #0x1c]
 str r3, [r8, #8]
 orr r3, r5, r0, lsl #16
 str r3, [r8, #12]
 ldr r3, [r1, #4]
 str r3, [r8, #16]
 vcvt.u32.f32 s15, s15
 vmov r3, s15
 vcvt.u32.f32 s14, s14
 vmov ip, s14
 orr r3, r3, ip, lsl #8
 vcvt.u32.f32 s13, s13
 vmov ip, s13
 orr r3, r3, ip, lsl #16
 str r3, [r8, #20]
 ldr r3, [r6, #0xc30]
 cmp r3, #0
 orreq lr, lr, #0x100
 str lr, [r8, #24]
 biceq lr, lr, #0x100
 ldr r3, [r1]
 str r3, [r8, #28]
 ldr ip, t
 ldr r3, [ip, #12]      @ color buscado (0x98ec3c), 0xffffffff = nada: copia la pila para ver quien llama
 vldr s15, [r8]
 vcvt.s32.f32 s15, s15
 vmov r7, s15
 cmp r3, r7
 bne f
 mvn r3, #0
 str r3, [ip, #12]
 ldr r8, [ip, #4]
 add r8, r8, #0xf000
 mov r7, #0
c1:
 ldr r3, [sp, r7, lsl #2]
 str r3, [r8, r7, lsl #2]
 add r7, r7, #1
 cmp r7, #400
 blt c1
f:
 pop {{r3, r7, r8}}
 mov r4, r1
 b #{0x105f44}
t: .word 0x98ec30
""")
    p.put(0x105f40,f'b #{ga("nop")}')
if 'sinorilla' not in sys.argv:  # sombras de los retratos: van en dos pasadas (recorte con textura y color liso encima) y solo se estiraba la segunda: franja oscura a la derecha
    assert w(0x105f3c)==0xe3a0e000 and w(0x106314)>>24==0xea and w(0x105ec8)==0x03a0e001 and w(0x105ecc)>>24==0x0a
    p.put(0x105f3c,f"""b #{p.add(f"""
 mov lr, #0
 ldr r4, t
 ldr r3, [r1]
 str r3, [r4]
 ldr r3, [r1, #4]
 str r3, [r4, #4]
 b #{0x105f40}
t: .word 0x98ec28
""")}""")
    p.put(0x106314,f"""b #{p.add(f"""
 cmp lr, #0
 ldr r4, t
 mvnne r3, #0
 ldreq r3, [r1]
 str r3, [r4]
 ldreq r3, [r1, #4]
 str r3, [r4, #4]
 b #{0x105f40}
t: .word 0x98ec28
""")}""")
    p.put(0x105ec8,f"""beq #{p.add(f"""
 ldr r4, t
 ldr r3, [r1]
 ldr lr, [r4]
 cmp r3, lr
 ldreq r3, [r1, #4]
 ldreq lr, [r4, #4]
 cmpeq r3, lr
 moveq lr, #0
 movne lr, #1
 b #{0x105f40}
t: .word 0x98ec28
""")}""")
if 'sinrayas' not in sys.argv:  # efectos pegados a la pantalla (rayas del aviso de ataque combinado...): a todo el ancho en modo ampliado
    assert struct.unpack_from('<I',p.code,0x22c3b8-B)[0]==0xed867a1c
    a=p.add(f"""
 vstr s14, [r6, #0x70]
 ldr r3, mo
 ldr r3, [r3]
 cmp r3, #1
 bxne lr
 vldr s0, k
 vldr s1, [r6, #0x40]
 vmul.f32 s1, s1, s0
 vstr s1, [r6, #0x40]
 vldr s1, [r6, #0x50]
 vmul.f32 s1, s1, s0
 vstr s1, [r6, #0x50]
 vldr s1, [r6, #0x60]
 vmul.f32 s1, s1, s0
 vstr s1, [r6, #0x60]
 vmul.f32 s1, s14, s0
 vstr s1, [r6, #0x70]
 bx lr
mo:
 .word 0x939054
k:
 .float 1.26
"""); p.put(0x22c3b8,f'bl #{a}')
if 'sinvolver' not in sys.argv:  # combate: tras cambiar de Persona se puede volver a cambiar (arrepentirse) mientras no se haya actuado
    assert struct.unpack_from('<I',p.code,0x112e54-B)[0]==0x03c33b01; p.put(0x112e54,'nop')
if 'komas' in sys.argv:  # prueba: 0x98ec40!=0 -> los retratos del ataque combinado salen de 0x98ec44 (tipo, 3 companeros, cuantos)
    assert struct.unpack_from('<I',p.code,0x1409d0-B)[0]==0xe1a06000
    a=p.add("""
 mov r6, r0
 ldrh ip, [r0]
 cmp ip, #0
 bxne lr
 ldr ip, ar
 ldr r1, [ip], #4
 cmp r1, #0
 movne r6, ip
 bx lr
ar:
 .word 0x98ec40
"""); p.put(0x1409d0,f'bl #{a}')
if 'bisec' in sys.argv:  # prueba: apaga en vivo los dibujos [lo,hi) de cada cuadro; 0x98ec00: cuadro,cuenta,lo,hi,pila...
    for fun,ini,sav in ((0x481b08,0xe92d40f0,'push {r4, r5, r6, r7, lr}'),(0x481c50,None,None)):
        w0=struct.unpack_from('<I',p.code,fun-B)[0]
        if ini is None:
            assert w0>>16==0xe92d,hex(w0); sav='.word %d'%w0
        a=p.add(f"""
 push {{r0-r4, lr}}
 ldr r3, tb
 ldr r2, fr
 ldr r2, [r2]
 ldr r1, [r3]
 cmp r1, r2
 ldreq r1, [r3, #4]
 movne r1, #0
 cmp r1, #1000
 bhs finta
 ldr r4, tabla
 add r4, r4, r1, lsl #4
 ldr r1, [sp, #20]
 str r1, [r4]
 ldr r1, [sp]
 str r1, [r4, #4]
 ldr r1, [sp, #4]
 str r1, [r4, #8]
 ldr r1, textu
 ldr r1, [r1]
 str r1, [r4, #12]
finta:
 ldr r2, fr
 ldr r2, [r2]
 ldr r1, [r3]
 cmp r1, r2
 str r2, [r3]
 ldr r1, [r3, #4]
 strne r1, [r3, #0x10]
 movne r1, #0
 add r2, r1, #1
 str r2, [r3, #4]
 ldr r2, [r3, #8]
 cmp r1, r2
 blo si
 ldr r2, [r3, #0xc]
 cmp r1, r2
 bhs si
 add r2, r3, #0x20
 mov r1, sp
 add r4, r3, #0x220
cp:
 ldr r0, [r1], #4
 str r0, [r2], #4
 cmp r2, r4
 blo cp
 pop {{r0-r4, pc}}
si:
 pop {{r0-r4, lr}}
 {sav}
 b #{fun+4}
tb:
 .word 0x98ec00
tabla:
 .word 0x97c000
textu:
 .word 0x93b58c
fr:
 .word 0x939048
"""); p.put(fun,f'b #{a}')
if 'traza2' in sys.argv:  # cada 128 cuadros: por cada pieza de la cola 2D, quien la dibuja y el recuadro que ocupa
    TB=0x98ec00; v0=p.code[0x10143c-B:0x101440-B]; v=struct.unpack('<I',v0)[0]&0xffffff; vx_=0x10143c+8+((v-(1<<24) if v>>23 else v)<<2)
    a=p.add(f"""
 push {{r0-r3, ip, lr}}
 vpush {{d6, d7}}
 ldr r3, tb
 vldr s14, [r0]
 vcvt.s32.f32 s14, s14
 vmov r1, s14
 vldr s14, [r0, #4]
 vcvt.s32.f32 s14, s14
 vmov r2, s14
 ldr ip, [r3]
 cmp r1, ip
 strlt r1, [r3]
 ldr ip, [r3, #4]
 cmp r2, ip
 strlt r2, [r3, #4]
 ldr ip, [r3, #8]
 cmp r1, ip
 strgt r1, [r3, #8]
 ldr ip, [r3, #12]
 cmp r2, ip
 strgt r2, [r3, #12]
 vpop {{d6, d7}}
 pop {{r0-r3, ip, lr}}
 b #{vx_}
tb:
 .word {TB}
"""); p.put(0x10143c,f'b #{a}')
    c=p.add(f"""
 push {{r0-r7, ip, lr}}
 vpush {{d0-d7}}
 ldr r5, tb
 {M('r1',0x939048)}
 ldr r1, [r1]
 tst r1, #127
 bne no
 ldr r1, [r5, #16]
 cmp r1, #0
 beq no
 ldr r2, [r5]
 ldr r3, [r5, #8]
 cmp r2, r3
 bgt no
 ldr r2, [r5, #20]
 ldr r3, [r5]
 ldr r0, [r5, #12]
 push {{r0}}
 ldr r0, [r5, #8]
 push {{r0}}
 ldr r0, [r5, #4]
 push {{r0}}
 adr r0, tx
 bl #{0x10ab70}
 add sp, sp, #12
no:
 mov r0, #0x4000
 str r0, [r5]
 str r0, [r5, #4]
 rsb r0, r0, #0
 str r0, [r5, #8]
 str r0, [r5, #12]
 ldr r0, [r4, #8]
 str r0, [r5, #16]
 ldr r0, [r4, #0x10]
 str r0, [r5, #20]
 vpop {{d0-d7}}
 pop {{r0-r7, ip, lr}}
 b #{an}
tb:
 .word {TB}
tx:
 .asciz "TN %x %x %d,%d..%d,%d"
"""); p.put(0x2b7b84,f'bl #{c}')
if 'traza' in sys.argv:  # anota cada 128 cuadros las piezas 2D (quien, cual, donde)
    a=p.add(f"""
 push {{r0-r3, ip, lr}}
 vpush {{d0-d3}}
 {M('r1',0x939048)}
 ldr r1, [r1]
 tst r1, #127
 bne no
 vcvt.s32.f32 s0, s0
 vcvt.s32.f32 s1, s1
 vmov r3, s1
 str r3, [sp, #-8]!
 vmov r3, s0
 mov r1, lr
 adr r0, tx
 bl #{0x10ab70}
 add sp, sp, #8
no:
 vpop {{d0-d3}}
 pop {{r0-r3, ip, lr}}
 push {{r4, r5, r6, r7, r8, lr}}
 b #{0x32ce28}
tx:
 .asciz "TZ %x %d %d %d"
""")
    p.put(0x32ce24,f'b #{a}')
# New 3DS a 804 MHz y con su segunda cache: el port llamaba a osSetSpeedup con una marca que nadie enciende (0x989948),
# asi que al arrancar y al volver de HOME pedia la velocidad de una 3DS normal. En una 3DS normal el sistema ignora la peticion
if 'sinturbo' not in sys.argv: p.put(0x485a14,'mov r0, #3'); p.put(0x485a18,'mov r0, #3')
# sonido: solo habia 0,2 s adelantados y cualquier tropiezo de la SD (en consola se vieron de 1,3 y 2 s al cargar retratos) cortaba la musica y las voces.
# Ahora 4 trozos de 24576 muestras para la primera voz (la musica) y de 16384 para las demas
if 'sinbufer' not in sys.argv:
    k=p.add("""
 cmp r4, #0
 mov r0, #0x40000
 moveq r0, #0x60000
 add r0, r0, #0x200
 b #0x10fa74
"""); p.put(0x10fa70,f'b #{k}')
    k=p.add("""
 cmp r6, #0
 mov lr, #0x10000
 moveq lr, #0x18000
 add lr, lr, #0x80
 add r0, r0, lr
 cmp r0, lr, lsl #2
 b #0x10efec
"""); p.put(0x10efe4,f'b #{k}')
    k=p.add("""
 ldr r1, [sp, #0x2c]
 cmp r1, #0
 mov r2, #0x4000
 moveq r2, #0x6000
 cmp r3, r2
 b #0x10f334
"""); p.put(0x10f330,f'b #{k}')
if 'paronsd' in sys.argv:  # solo pruebas: una de cada 12 lecturas de sonido se queda parada 1,3 s
    k=p.add(f"""
 push {{r0-r4, lr}}
 {M('r4',0x98ecf8)}
 ldr r0, [r4]
 add r0, r0, #1
 cmp r0, #12
 movge r0, #0
 str r0, [r4]
 blt psd
 {M('r0',1300000000)}
 mov r1, #0
 bl #{0x48eccc}
psd:
 pop {{r0-r4, lr}}
 b #{0x4958dc}
"""); p.put(0x10e8dc,f'bl #{k}')
    k=p.add(f"""
 push {{r0-r4, lr}}
 ldr r0, [sp, #0x2c]
 mov r2, #4
pvb:
 ldrb r3, [r0, #0xd5]
 sub r3, r3, #1
 cmp r3, #1
 bls pvf
 add r0, r0, #0x18
 subs r2, r2, #1
 bne pvb
 {M('r4',0x98ed00)}
 ldr r0, [r4]
 add r0, r0, #1
 str r0, [r4]
pvf:
 pop {{r0-r4, lr}}
 b #{0x487cec}
"""); p.put(0x10f3b8,f'bl #{k}')  # cuenta en 0x98ed00 las veces que la cola estaba vacia (1 por cada pista que arranca es normal)
# huecos de textura: al soltar una textura fija se comparaba con los huecos que quedaban (+0x350) y no con el total (+0x34c): siempre "bad slot" y no se devolvia nunca.
# Se iban gastando con cada cambio de zona y combate (196 -> 0) hasta dejar sin sitio a las demas
if 'sinhuecos' not in sys.argv:
    p.put(0x43c760,'ldr r0, [r0, #0x34c]'); p.put(0x43cc94,'ldr lr, [lr, #0x34c]')
# combate: una unidad cuya carga se cancelo quedaba "lista" sin modelo (+0xdc = 0) y se recorria una lista vacia sin fin (cuelgue o cierre). Sin modelo no hay nada que preparar
if 'sinmodelo' not in sys.argv:
    k=p.add("""
 ldr r1, [r0, #0xdc]
 cmp r1, #0
 bxeq lr
 push {r4, lr}
 b #0x2670d4
"""); p.put(0x2670d0,f'b #{k}')
    k=p.add("""
 cmp r0, #0
 bxeq lr
 push {r4, r5, r6, r7, r8, lr}
 b #0x2f1884
"""); p.put(0x2f1880,f'b #{k}')
# un guion que pide otro evento justo cuando un salto esta quitando el anterior: el gestor ya no existe y se leia memoria invalida (cierre). Ahora espera
k=p.add("""
 bl #0x1a19c4
 cmp r0, #0
 moveq r3, #0
 beq #0x215418
 ldr r0, [r5, #4]
 b #0x215428
"""); p.put(0x215424,f'b #{k}')
# al salir se devolvia toda la memoria con hilos del programa todavia vivos (su pila esta ahi): cierre feo de la consola.
# Si no hay que volver a otro programa, terminar directamente: el sistema libera todo solo.
# Abierto desde el Homebrew Launcher, libctru deja pendiente el aviso al menu HOME (0x4894c8): se da sin devolver antes la memoria
if 'sinfin' not in sys.argv:
    k=p.add(f"""
 {M('r3',0x98cca8)}
 ldr r3, [r3]
 cmp r3, #0
 beq #{0x48ec9c}
 {M('r2',0x4894c8)}
 cmp r3, r2
 bne otro
 {M('r1',0x98ec4c)}
 mov r0, #3
 str r0, [r1]
 blx r3
 b #{0x48ec9c}
otro:
 mov r4, #0
 b #{0x48f50c}
"""); p.put(0x48f508,f'b #{k}')
# modo 3D para New 3DS (modulos/tres): apagado con el deslizador abajo
if 'sin3d' not in sys.argv and 'hd' in sys.argv:
    def ojos(a,cod,j,pos):  # copia el programa de vertices a[...] con dos instrucciones antes de escribir la posicion
        o=a-RO; b=bytes(p.dat[o:o+0x500]); assert b[:4]==b'DVLB'; ve,=struct.unpack_from('<I',b,8); assert b[12:16]==b'DVLP'
        co,cn,oo,on=struct.unpack_from('<4I',b,12+8); assert cn==cod and on==20
        c=list(struct.unpack_from(f'<{cn}I',b,12+co)); assert c[j]==pos
        c[j:j]=[0x38<<26|0x15<<24|0x15<<17|0x78<<10|0x15<<5|20, 0x15<<21|0x79<<12|0x15<<7|21]  # pos+=pos.wwww*c88; pos+=c89
        od=b[12+oo:12+oo+8*on]+struct.pack('<4I',0x0d86dfef,0,0x0006c36f,0)
        cab=bytearray(b[12:12+co]); assert co==40,co
        nco=co; noo=nco+4*len(c); struct.pack_into('<4I',cab,8,nco,len(c),noo,on+2); struct.pack_into('<I',cab,24,noo+len(od))
        v=bytearray(b[ve:]); mi,fin=struct.unpack_from('<II',v,8); assert (mi,fin)==(0,cn),(mi,fin); struct.pack_into('<I',v,12,fin+2)
        x=max(struct.unpack_from('<I',v,0x18+8*k)[0]+struct.unpack_from('<I',v,0x1c+8*k)[0]*t for k,t in ((0,20),(1,4),(2,8),(3,8),(4,1)))
        return p.data(b'DVLB'+struct.pack('<II',1,12+noo+len(od))+bytes(cab)+struct.pack(f'<{len(c)}I',*c)+od+bytes(v[:x+3&~3]))
    for q,a,cod,j,pos in ((0x101ef4,0x4b2d70,33,7,0x4c015007),(0x101f28,0x4b2a80,69,43,0x4c01500d)):  # al cargarlos (DVLB_ParseFile)
        k=ojos(a,cod,j,pos); x=p.add(f"{M('r0',k)}\nb #{0x487774}"); p.put(q,f'bl #{x}')
    TR=p.modulo('tres','t.c',defs=('-DPT=0x98ecf0','-DFUERZA=.022f','-DCERCA=0x98ecf4','-DDOSDS=0x98ecfc')+(('-DFORZA2DS',) if 'dosds' in sys.argv else ())+(('-DDICE',) if 'dice' in sys.argv else ())+(('-DGPU=(*(volatile u32*)0x98ecd0)',) if 'gpufinge' in sys.argv else ())+tuple('-DNIVEL='+a[6:] for a in sys.argv if a.startswith('nivel=')),LOGF=0x10ab70,recorta=0x481254,cfgabre=0x48ab08,cfgcierra=0x48abb0,pregunta=0x48ed94,lineal=0x483930,pide=0x10b680,mete=0x486780,pasa=0x4824e4,restaura=0x480f34)
    e_=p.add(f"push {{r0-r3, ip, lr}}\nbl #{TR['empieza']}\npop {{r0-r3, ip, lr}}\nb #{0x48241c}")
    p.put(0x10241c,f"bl #{TR['recorte']}")
    p.put(0x1023c4,f'bl #{e_}'); p.put(0x482a5c,f"bl #{TR['presenta']}")
    # Old 2DS: siempre con suavizado (la reduccion a 400 puntos necesita el dibujo de 800x480)
    k=p.add(f"push {{r1, r2, r3, lr}}\nbl #{j_su}\nmov r1, r0\npush {{r1}}\nbl #{TR['modelo']}\npop {{r1}}\ncmp r0, #0\nmov r0, r1\n{M('r1',0x98eca0)}\nmovne r2, #1\nstrne r2, [r1]\nmovne r0, #480\npop {{r1, r2, r3, pc}}")
    p.put(0x101e7c,f'bl #{k}')
# memoria de video: el port pedia 16 MB fijos en todos los modelos. Si una textura no cabe se dibuja lisa (cuadro blanco). Con memoria de sobra (New 3DS) se usan 32 MB; en Old 3DS queda igual
k_=[a for a in sys.argv if a.startswith('lineal=')]  # solo para pruebas: tamano en KB
if 'sinlineal' not in sys.argv:
    k=p.add(f"""
 {M('r1',int(k_[0][7:])<<10) if k_ else 'cmp r2, #0x4800000'}
 {'' if k_ else 'movhs r1, #0x2000000'}
 str r1, [r5]
 sub r3, r2, r1
 b #0x48e884
"""); p.put(0x48e880,f'b #{k}')
# guardar sin congelar la pantalla: la escritura va en un hilo aparte ('sinhilo' lo quita)
if 'sinhilo' not in sys.argv:
    GH=p.modulo('guardar','g.c',escribe=0x10d2b4,estado=0x10d694,hilo=0x485ef4)
    for a in (0x286488,0x2869f0,0x286a3c): p.put(a,f"bl #{GH['guarda']}")
    p.put(0x286378,f"bl #{GH['pregunta']}")
    p.put(0x286408,'nop')  # anotaba el paso del guardado en cada cuadro: mientras espera serian cientos de lineas a la SD
# solo para pruebas: fallaop=OP,CODIGO hace fallar ese paso del guardado (3 mirar, 6 escribir, 7 crear, 8 carpeta)
# botones de 3DS en lugar de los de PS2: en los dibujos (menus, guardar, barajado, avisos sobre la gente...) y en los dialogos (cuadrado = Y, triangulo = X, equis = A)
if 'sinbotones' not in sys.argv:
    BT=p.modulo('botones','t.c',BOT=p.archivo('botones','b.bin'))
    assert w(0x103734)==0xeb000000|((0x1024a8-0x103734-8)>>2&0xffffff) and w(0x21804c)==0xeb000000|((0x217cf8-0x21804c-8)>>2&0xffffff)
    p.put(0x103734,"bl #%d"%p.add(f"push {{r0, lr}}\nbl #{BT['cambia']}\npop {{r0, lr}}\nb #{0x1024a8}"))
    p.put(0x21804c,"bl #%d"%p.add(f"""
 sub ip, r0, #0x8200
 cmp ip, #0xc7
 moveq r0, #89
 cmp ip, #0xc9
 moveq r0, #88
 cmp ip, #0xae
 moveq r0, #65
 b #{0x217cf8}"""))
# solo para pruebas: lentasd=MS hace que cada escritura de la partida tarde eso, como una SD lenta
k_=[a for a in sys.argv if a.startswith('lentasd=')]
if k_:
    n_=int(k_[0][8:])*1000000
    p.put(0x10d324,"bl #%d"%p.add(f"push {{r0, r1, r2, r3, r4, lr}}\n{M('r0',n_&0xffffffff)}\nmov r1, #{n_>>32}\nbl #{0x48eccc}\npop {{r0, r1, r2, r3, r4, lr}}\nb #{0x49a9ac}"))
k_=[a for a in sys.argv if a.startswith('fallaop=')]
if k_:
    o_,c_=[int(x,0) for x in k_[0][8:].split(',')]
    k=p.add(f"cmp r2, #{o_}\nldr lr, [r3, #4]\nbne si\n{M('lr',c_)}\nsi:\nb #0x10d6b0"); p.put(0x10d6ac,f'b #{k}')
p.save(sys.argv[1])
