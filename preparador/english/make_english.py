#!/usr/bin/env python3
"""Build an English port from a locally supplied base 3DSX and the project sources."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent

# Project modules required by fix.py but missing in some older checkouts.
DEPURA = {'i.c': 'typedef unsigned int u32; typedef unsigned short u16;\n#define V(a) (*(volatile u32*)(a))\nextern void LOGF(const char*,...); extern int lista(u32,int,int), indices(u32,const u16*,int);\ntypedef struct{ float x,y,z; u32 c; float nx,ny,nz,u,v; } vt;\n#define I(f) ((int)(f))\nstatic __attribute__((noinline,section(".t.0"))) void di(int q,u32 pr,int n,const u16*ix){\n  static const char F[] __attribute__((section(".t.r")))="INM%d %lu pr%lx n%d de%d c%08lx,%08lx te%lx a%lx t%lx (%d,%d,%d)(%d,%d,%d) ult(%d,%d,%d) lr%lx\\n";\n  const vt*v=(const vt*)V(0x93d568-0xb38); int m=(int)V(0x93d568-0xb34); const vt*a=v+(ix?ix[0]:0),*b=v+(ix?ix[1]:1),*c=v+(ix?ix[n-1]:n-1);\n  if((V(0x939048)&63)==0&&v) LOGF(F,q,V(0x939048),pr,n,m,a->c,c->c,V(0x93b570+0x1c),V(0x939060),V(0x939064),I(a->x),I(a->y),I(a->z),I(b->x),I(b->y),I(b->z),I(c->x),I(c->y),I(c->z),0);\n}\n__attribute__((section(".s.0"),used)) void uno(u32 pr,int f,int n){ di(1,pr,n,0); lista(pr,f,n); }\n__attribute__((section(".s.1"),used)) int dos(u32 pr,const u16*ix,int n){ di(2,pr,n,ix); return indices(pr,ix,n); }\n', 'k.c': '// cartas (barajado, Velvet): cada cara solo se pinta si mira a la camara; el port no sabia ocultar la de atras\ntypedef unsigned int u32; typedef unsigned short u16;\n#define V(a) (*(volatile u32*)(a))\nextern int pinta(u32,u16*,int); extern u32 camara(void); extern float*marco(u32);\n__attribute__((section(".s.0"),used)) int cara(u32 p,u16*ix,int n){\n    const float*M=(const float*)(0x93d568-0xb30),*C=marco(V(camara()+4)); const char*b=(const char*)V(0x93d568-0xb38); float q[3][3],a[3],c[3],s; int i,j;\n    if(!b) return 1;\n    for(i=0;i<3;i++){ const float*v=(const float*)(b+36*ix[i]); for(j=0;j<3;j++) q[i][j]=v[0]*M[j]+v[1]*M[4+j]+v[2]*M[8+j]+M[12+j]; }\n    for(j=0;j<3;j++){ a[j]=q[1][j]-q[0][j]; c[j]=q[2][j]-q[0][j]; }\n    s=(a[1]*c[2]-a[2]*c[1])*(C[12]-q[0][0])+(a[2]*c[0]-a[0]*c[2])*(C[13]-q[0][1])+(a[0]*c[1]-a[1]*c[0])*(C[14]-q[0][2]);\n    return s>0?pinta(p,ix,n):1;\n}\n', 'd.c': 'typedef unsigned int u32; typedef unsigned short u16;\n#define V(a) (*(volatile u32*)(a))\nextern void anima(u32),pinta(u32,u16*,int), LOGF(const char*,...);\n#define LEE(s,p) ((void(*)(u32,u32*))V(0x887304))(s,p)\n#define N V(CNT)\nstatic __attribute__((section(".t.0"),noinline)) int e(u32 a){ return (int)(*(float*)a*100.f); }\n__attribute__((section(".s.0"),used)) void testigo(u32 p,u16*ix,int n){\n    static const char A[] __attribute__((section(".t.r")))="CARTA m %d %d %d | %d %d %d";\n    static const char B[] __attribute__((section(".t.r")))="CARTA e t%lx z%lu,%lu b%lu,%lu,%lu c%lu 14:%lu";\n    static const char C[] __attribute__((section(".t.r")))="CARTA v %d %d %d uv %d %d col %lx tex %lx,%lx";\n    u32 M=0x93d568-0xb30,v=V(0x93d568-0xb38),k,s[8]; static const unsigned char Q[] __attribute__((section(".t.r")))={1,6,8,10,11,12,20,14};\n    if((V(0x939048)&126)==0){\n        LOGF(A,e(M),e(M+4),e(M+8),e(M+16),e(M+20),e(M+24)); LOGF(A,e(M+32),e(M+36),e(M+40),e(M+48),e(M+52),e(M+56));\n        for(k=0;k<8;k++) LEE(Q[k],&s[k]); LOGF(B,s[0],s[1],s[2],s[3],s[4],s[5],s[6],s[7]);\n        for(k=0;k<4;k+=3) LOGF(C,e(v+k*36),e(v+k*36+4),e(v+k*36+8),e(v+k*36+28),e(v+k*36+32),V(v+k*36+24),s[0]?V(s[0]):0,s[0]?V(s[0]+0x18):0);\n        LOGF(A,e(0x93b68c),e(0x93b690),e(0x93b694),V(0x93b570+0xc1c),V(0x93b570+0x118),V(0x93d568-0xaec));\n    }\n    pinta(p,ix,n);\n}\n\n__attribute__((section(".s.0"),used)) void entra(u32 m){\n    static const char D[] __attribute__((section(".t.r")))="CARTA entra %lx tipo %lu f %lx fa8 %lx";\n    if((V(0x939048)&62)==0) LOGF(D,m,V(m+4),V(m),V(m+0xfa8));\n    anima(m);\n}\n', 'f.c': 'typedef unsigned int u32; typedef unsigned short u16;\n#define V(a) (*(volatile u32*)(a))\nextern void LOGF(const char*,...); extern void plano(u32,const float*,const u16*,int);\n__attribute__((section(".s.0"),used)) void dosd(u32 pr,const float*v,const u16*ix,int n){\n  static const char F[] __attribute__((section(".t.r")))="FAN %lu pr%lu n%d ix%d te%lx a%lx t%lx pila",G[] __attribute__((section(".t.r")))=" %lx",H[] __attribute__((section(".t.r")))="\\nFP %d,%d %lx";\n  u32*sp=(u32*)&sp; int k,c=0;\n  if((V(0x939048)&63)<2&&V(V(V(0x764298)+0x38)+4)==11&&(pr==5||n>4)){ LOGF(F,V(0x939048),pr,n,ix?ix[0]:-1,V(0x93b570+0x1c),V(0x939060),V(0x939064));\n    for(k=0;k<90&&c<7;k++) if(sp[k]>0x107200&&sp[k]<0x4af000&&V(sp[k]-4)>>24==0xeb){ LOGF(G,sp[k]-4); c++; }\n    for(k=0;k<n&&k<14;k++){ const float*q=v+16*(ix?ix[k]:k); LOGF(H,(int)q[0],(int)q[1],((u32*)q)[8]); } }\n  plano(pr,v,ix,n);\n}\n'}
TRANSLATIONS = {
    "Clima de la semana": "Weekly weather", "V\\303\\255nculos": "Social Links",
    "A\\303\\272n no tienes v\\303\\255nculos.\\0Habla con la gente del pueblo.": "No Social Links yet.\\0Talk to people around town.",
    "Hoy llueve": "Rain today", "Ma\\303\\261ana llueve": "Rain tomorrow",
    "Lluvia en %d d\\303\\255as": "Rain in %d days", "Sin lluvia": "No rain",
    "Piso %d": "Floor %d", "Explorado %d%%": "Explored %d%%",
    "Escaleras": "Stairs", "Cofre": "Chest", "Puerta": "Door", "T\\303\\272": "You",
    "Castillo Yukiko\\0Ba\\303\\261o de vapor\\0Marukyu\\0Void Quest\\0Laboratorio\\0Cielo\\0Magatsu Inaba\\0Yomotsu Hirasaka":
    "Yukiko's Castle\\0Steamy Bathhouse\\0Marukyu Striptease\\0Void Quest\\0Secret Laboratory\\0Heaven\\0Magatsu Inaba\\0Yomotsu Hirasaka",
    "Loco\\0Mago\\0Sacerdotisa\\0Emperatriz\\0Emperador\\0Hierofante\\0Amantes\\0Carro\\0Justicia\\0Ermita\\303\\261o\\0Fortuna\\0Fuerza\\0Colgado\\0Muerte\\0Templanza\\0Diablo\\0Torre\\0Estrella\\0Luna\\0Sol\\0Juicio\\0Mundo":
    "Fool\\0Magician\\0Priestess\\0Empress\\0Emperor\\0Hierophant\\0Lovers\\0Chariot\\0Justice\\0Hermit\\0Fortune\\0Strength\\0Hanged Man\\0Death\\0Temperance\\0Devil\\0Tower\\0Star\\0Moon\\0Sun\\0Judgement\\0World",
    "DOMINGO\\0LUNES\\0MARTES\\0MI\\303\\211RCOLES\\0JUEVES\\0VIERNES\\0S\\303\\201BADO": "SUNDAY\\0MONDAY\\0TUESDAY\\0WEDNESDAY\\0THURSDAY\\0FRIDAY\\0SATURDAY",
    "DOM\\0LUN\\0MAR\\0MI\\303\\211\\0JUE\\0VIE\\0S\\303\\201B": "SUN\\0MON\\0TUE\\0WED\\0THU\\0FRI\\0SAT",
    "ABRIL\\0MAYO\\0JUNIO\\0JULIO\\0AGOSTO\\0SEPTIEMBRE\\0OCTUBRE\\0NOVIEMBRE\\0DICIEMBRE\\0ENERO\\0FEBRERO\\0MARZO":
    "APRIL\\0MAY\\0JUNE\\0JULY\\0AUGUST\\0SEPTEMBER\\0OCTOBER\\0NOVEMBER\\0DECEMBER\\0JANUARY\\0FEBRUARY\\0MARCH",
    "MADRUGADA\\0MA\\303\\221ANA\\0MEDIOD\\303\\215A\\0TARDE\\0DESPU\\303\\211S DE CLASE\\0NOCHE":
    "EARLY MORNING\\0MORNING\\0NOON\\0AFTERNOON\\0AFTER SCHOOL\\0NIGHT",
    "Equipo de investigaci\\303\\263n": "Investigation Team", "El zorro": "Fox",
    "Club deportivo": "Sports Club", "Club cultural": "Culture Club", "Equipo de la verdad": "Truth Team",
    "CASTILLO\\0BA\\303\\221O\\0MARUKYU\\0VOID QUEST\\0LABORATORIO\\0CIELO\\0MAGATSU\\0YOMOTSU\\0MUNDO":
    "CASTLE\\0STEAMY\\0MARUKYU\\0VOID QUEST\\0LABORATORY\\0HEAVEN\\0MAGATSU\\0YOMOTSU\\0WORLD",
    "DE YUKIKO\\0DE VAPOR\\0STRIPTEASE\\0EL VIDEOJUEGO\\0SECRETO\\0EL PARA\\303\\215SO\\0INABA\\0HIRASAKA\\0MANDALA":
    "YUKIKO'S\\0BATHHOUSE\\0STRIPTEASE\\0THE GAME\\0SECRET\\0PARADISE\\0INABA\\0HIRASAKA\\0MANDALA",
    "Semana sin lluvia": "No rain this week", "de 21": "of 21", "de %d": "of %d",
    "A\\303\\272n no tienes v\\303\\255nculos. Habla con la gente.": "No Social Links yet. Talk to people.",
    "A\\303\\272n sin descubrir": "Not discovered yet", "SIN MAPA": "NO MAP",
    "Se siente una": "You sense a", "presencia muy fuerte...": "powerful presence...",
    "FALTA WIKI.BIN": "MISSING WIKI.BIN", "Copia wiki.bin en la carpeta Persona4Port de la SD.": "Copy wiki.bin to the Persona4Port folder.",
    "A\\303\\232N NO HAY PERSONAS": "NO PERSONAS YET", "Toca aqu\\303\\255 para verlas todas.": "Tap here to see all.",
    "VISTAS": "SEEN", "VER TODAS": "VIEW ALL", "ARCANO": "ARCANA",
    'v?"Ya la":"Sin"': 'v?"Already":"Not yet"', 'v?"viste":"ver"': 'v?"seen":"seen"',
    "ABAJO.BIN ES VIEJO": "OLD ABAJO.BIN", "Vuelve a usar el instalador nuevo del port.": "Run the new installer of the port again.", "Copia tele.bin en la carpeta Persona4Port de la SD.": "Copy tele.bin to the Persona4Port folder.",
    "\\302\\241CUIDADO!": "WARNING!", "Saltar cambia la historia:": "Jumping changes the story:", "puedes perderte partes del juego.": "you can miss parts of the game.",
    "Guarda antes en otra ranura. Para": "Save first in another slot. To", "volver, carga esa partida.": "go back, load that save.",
    "Toca otra vez el bot\\303\\263n: saltar": "Tap the button again: jump", "Toca otro sitio: cancelar": "Tap elsewhere: cancel",
    "L / R: mover la c\\303\\241mara": "L / R: turn the camera",
    "%d cuadros por segundo": "%d frames per second", "Toca una fila para cambiarla": "Tap a row to change it",
    "Hecho con Claude": "Made with Claude",
}

TRANSLATIONS.update({'ABRIL\\0MAYO\\0JUNIO\\0JULIO\\0AGOSTO\\0SEPTIEMBRE\\0OCTUBRE\\0NOVIEMBRE\\0DICIEMBRE\\0ENERO\\0FEBRERO\\0MARZO': 'APRIL\\0MAY\\0JUNE\\0JULY\\0AUGUST\\0SEPTEMBER\\0OCTOBER\\0NOVEMBER\\0DECEMBER\\0JANUARY\\0FEBRUARY\\0MARCH', 'Equipo de investigaci\\303\\263n\\0Yosuke Hanamura\\0Yukiko Amagi\\0Margaret\\0Kanji Tatsumi\\0Ryotaro Dojima\\0Rise Kujikawa\\0Chie Satonaka\\0Nanako Dojima\\0El zorro\\0Naoto Shirogane\\0Club deportivo\\0Naoki Konishi\\0Hisano Kuroda\\0Eri Minami\\0Sayoko Uehara\\0Shu Nakajima\\0Teddie\\0Ai Ebihara\\0Club cultural\\0Equipo de la verdad\\0': 'Investigation Team\\0Yosuke Hanamura\\0Yukiko Amagi\\0Margaret\\0Kanji Tatsumi\\0Ryotaro Dojima\\0Rise Kujikawa\\0Chie Satonaka\\0Nanako Dojima\\0Fox\\0Naoto Shirogane\\0Sports Club\\0Naoki Konishi\\0Hisano Kuroda\\0Eri Minami\\0Sayoko Uehara\\0Shu Nakajima\\0Teddie\\0Ai Ebihara\\0Culture Club\\0Truth Team\\0', '%d cuadros por segundo': '%d frames per second', 'AÃºn no tienes vÃ\xadnculos. Habla con la gente.': 'No Social Links yet. Talk to people around town.', 'AÃºn sin descubrir': 'Not discovered yet', 'AÃ\x9aN NO HAY PERSONAS': 'NO PERSONAS YET', 'ARCANO': 'ARCANA', 'SEGUNDA FORMA': 'SECOND FORM', 'SIN MAPA': 'NO MAP', 'Semana sin lluvia': 'No rain this week', 'Se siente una': 'You sense a', 'presencia muy fuerte...': 'powerful presence...', 'Sentiste un aumento...': 'You feel a bond growing...', 'VER TODAS': 'VIEW ALL', 'VISTAS': 'SEEN', 'Ya la': 'Already', 'viste': 'seen', 'Sin': 'Not yet', 'ver': 'seen', 'Copia tele.bin en la carpeta Persona4Port de la SD.': 'Copy tele.bin to the Persona4Port folder on the SD.', 'Copia wiki.bin en la carpeta Persona4Port de la SD.': 'Copy wiki.bin to the Persona4Port folder on the SD.', 'FALTA TELE.BIN': 'MISSING TELE.BIN', 'FALTA WIKI.BIN': 'MISSING WIKI.BIN', 'Hecho con Claude': 'Made with Claude', 'Toca una fila para cambiarla': 'Tap a row to change it', 'de 21': 'of 21', 'de %d': 'of %d'})

# Uppercase labels in the newer lower-screen renderer.
TRANSLATIONS.update({
    r"LOCO\0MAGO\0SACERDOTISA\0EMPERATRIZ\0EMPERADOR\0HIEROFANTE\0AMANTES\0CARRO\0JUSTICIA\0ERMITA\303\221O\0FORTUNA\0FUERZA\0COLGADO\0MUERTE\0TEMPLANZA\0DIABLO\0TORRE\0ESTRELLA\0LUNA\0SOL\0JUICIO\0MUNDO":
    r"FOOL\0MAGICIAN\0PRIESTESS\0EMPRESS\0EMPEROR\0HIEROPHANT\0LOVERS\0CHARIOT\0JUSTICE\0HERMIT\0FORTUNE\0STRENGTH\0HANGED MAN\0DEATH\0TEMPERANCE\0DEVIL\0TOWER\0STAR\0MOON\0SUN\0JUDGEMENT\0WORLD",
    r"CASTILLO\0BA\303\221O\0MARUKYU\0VOID QUEST\0LABORATORIO\0CIELO\0MAGATSU\0YOMOTSU\0MUNDO":
    r"CASTLE\0BATHHOUSE\0MARUKYU\0VOID QUEST\0LABORATORY\0HEAVEN\0MAGATSU\0YOMOTSU\0WORLD",
    r"DE YUKIKO\0DE VAPOR\0STRIPTEASE\0EL VIDEOJUEGO\0SECRETO\0EL PARA\303\215SO\0INABA\0HIRASAKA\0MANDALA":
    r"YUKIKO'S\0STEAMY\0STRIPTEASE\0THE GAME\0SECRET\0PARADISE\0INABA\0HIRASAKA\0MANDALA",
})

def translate_c(text):
    import re
    # Only rewrite C string literals. Function names and engine lookup keys stay intact.
    literal = re.compile(r'"((?:\\.|[^"\\])*)"')
    def replace(m):
        s = m.group(1)
        if s in TRANSLATIONS:
            return '"' + TRANSLATIONS[s] + '"'
        return m.group(0)
    text = literal.sub(replace, text)
    return text.replace('v?"Ya la":"Sin"', 'v?"Already":"Not yet"').replace('v?"viste":"ver"', 'v?"seen":"seen"')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--project", type=Path, required=True, help="Checkout of p4-3ds-beta")
    ap.add_argument("--base", type=Path, required=True, help="Your compatible original base 3DSX")
    ap.add_argument("--zig", type=Path, required=True, help="Zig 0.13 executable")
    ap.add_argument("--output", type=Path, required=True)
    a = ap.parse_args()
    project = a.project.resolve()
    base = a.base.resolve()
    zig = a.zig.resolve()
    output = a.output.resolve()
    if not base.is_file() or not zig.is_file():
        ap.error("Base and Zig must exist.")
    if base.read_bytes()[:4] != b"3DSX":
        ap.error("Base is not a 3DSX.")
    if output.exists():
        ap.error("Output already exists; choose a new filename.")
    with tempfile.TemporaryDirectory(prefix="p4-en-") as temp:
        stage = Path(temp)
        for folder in (project / "modulos").iterdir():
            if folder.is_dir():
                shutil.copytree(folder, stage / folder.name)
        if not (stage / "depura").exists():
            (stage / "depura").mkdir()
            for name, source in DEPURA.items():
                (stage / "depura" / name).write_text(source)
        for filename in ("a.c", "b.c"):
            f = stage / "abajo" / filename
            f.write_text(translate_c(f.read_text()))
        for filename in ("fix.py", "patch.py"):
            text = (project / "parches" / filename).read_text()
            text = text.replace("'/ruta/al/proyecto/work'", "str(__import__('pathlib').Path(__file__).parent)")
            if filename == "patch.py":
                text = text.replace("D='/ruta/al/proyecto/'", "D=__import__('os').environ['P4_STAGE']+'/'")
                text = text.replace("Z=D+'zigdl/ziglang/zig'", "Z=__import__('os').environ['P4_ZIG']")
            else:
                text = text.replace("b'QUEDAR'", "b'KEEP'")
                text = text.replace("' > ¿Quieres", "' > Do you want")  # handled below
                old = "'> ¿Quieres quedarte con\\n@?\\n'.encode('latin1')"
                assert old in text
                text = text.replace(old, "b'> Keep\\n@?\\n'")
                text = text.replace("b'> Dejaste ir a @.\\n", "b'> You let @ go.\\n")
                # Localize the original port's legacy menu labels. Each slot is
                # limited to its existing zero-padded storage.
                legacy = {
                    "Pelea": "Battle", "Piso": "Floor", "Mapa %d-%d": "Map %d-%d",
                    "Escena %d-%d": "Scene %d-%d", "Video %d": "Video %d",
                    "Saltando...": "Jumping...", "Nv %d": "Lv %d", "VAMOS!": "GO!",
                    "%d pasos/s  ": "%d steps/s  ", "Pasar textos solo": "Auto-advance",
                    "Madrugada": "Early AM", "Mediodía": "Noon", "Tarde": "Afternoon",
                    "Después de clase": "After school", "Noche": "Night",
                    "Protagonista": "Protagonist", "GRUPO": "PARTY", "SALTOS": "JUMPS",
                    "AJUSTES": "OPTIONS", "Tienda de armas": "Weapon shop",
                    "Tienda de objetos": "Item shop", "Fusion (Velvet)": "Velvet fusion",
                    "Calendario": "Calendar", "Poner nombre": "Name entry",
                    "Patio de comidas": "Food court", "Titulo": "Title",
                    "PELEA": "BATTLE", "MAPA": "MAP", "ESCENA": "SCENE",
                    "MAZM.": "DUNG.", "LUGAR": "PLACE", "VIDEO": "VIDEO",
                }
                hook = "\n# English legacy menu labels\n"
                hook += "legacy = " + repr(legacy) + "\n"
                hook += """for old, new in legacy.items():
    old, new = old.encode(), new.encode()
    lo, hi = 0x4000, 0x5000
    pos = p.dat.find(old + b'\\0', lo, hi)
    if pos < 0: continue
    end = pos + len(old)
    while end < hi and p.dat[end] == 0: end += 1
    if len(new) + 1 > end - pos: continue
    p.dat[pos:end] = new.ljust(end-pos, b'\\0')
"""
                text = text.replace("p.save(sys.argv[1])", hook + "\np.save(sys.argv[1])")
                # Retain the original English stat names.
                start = text.index("    # nombres de los atributos al subir de nivel la Persona")
                end = text.index("    # boton circular:", start)
                text = text[:start] + text[end:]
                # Always use English game messages, even if an old es.bin remains on the SD.
                anchor = "# v7: causa"
                text = text.replace(anchor, """i=0x4b2fc4-RO; o=b'sdmc:/3ds/Persona4Port/es.bin'; assert p.dat[i:i+len(o)]==o; p.dat[i:i+len(o)]=o.replace(b'es.bin',b'en.bin')
# v7: causa""", 1)
            (stage / filename).write_text(text)
        (stage / "p4.py").write_text(P4_LOADER)
        env = os.environ.copy()
        env.update(P4_STAGE=str(stage), P4_ZIG=str(zig), P4_BASE=str(base))
        subprocess.run([sys.executable, str(stage / "fix.py"), str(stage / "English.3dsx"), "hd"],
                       cwd=stage, env=env, check=True)
        result = (stage / "English.3dsx").read_bytes()
        if result[:4] != b"3DSX":
            raise RuntimeError("Invalid output.")
        with output.open("xb") as f:
            f.write(result)
    print("Built:", output)


# Load and relocate the supplied base as expected by the project's patcher.
P4_LOADER = """
import os, struct
raw = open(os.environ['P4_BASE'], 'rb').read()
hs, rh = struct.unpack('<HH', raw[4:8])
cs, rs, ds, bss = struct.unpack('<IIII', raw[16:32])
al = lambda x: (x + 0xfff) & ~0xfff
B = 0x100000
RO = B + al(cs)
DA = RO + al(rs)
END = DA + al(ds)
o = hs + 3 * rh
mem = bytearray(END-B)
mem[0:cs] = raw[o:o+cs]
mem[RO-B:RO-B+rs] = raw[o+cs:o+cs+rs]
mem[DA-B:DA-B+ds-bss] = raw[o+cs+rs:o+cs+rs+ds-bss]
p = o+cs+rs+ds-bss
segs = [(B,cs),(RO,rs),(DA,ds)]
cnt = [struct.unpack('<II',raw[hs+i*rh:hs+i*rh+8]) for i in range(3)]
def tr(a):
    if a < al(cs): return B+a
    if a < al(cs)+al(rs): return RO+a-al(cs)
    return DA+a-al(cs)-al(rs)
relocs = set()
for (base,_),(na,nr) in zip(segs,cnt):
    for k,n in ((0,na),(1,nr)):
        pos = base
        for i in range(n):
            sk,pa = struct.unpack('<HH',raw[p:p+4]); p += 4
            pos += sk*4
            for j in range(pa):
                v, = struct.unpack_from('<I',mem,pos-B)
                a = tr(v & 0x0fffffff)
                struct.pack_into('<I',mem,pos-B,a if k==0 else (a-pos)&0xffffffff)
                relocs.add(pos); pos += 4
def w(a): return struct.unpack_from('<I',mem,a-B)[0]
"""

if __name__ == "__main__":
    main()
