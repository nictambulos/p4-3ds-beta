// PS2: un pixel que no pasa la prueba de alfa puede pintar color SIN tapar la profundidad (AFAIL=FB_ONLY). El port escribia
// la profundidad de todo lo que tuviera alfa>0 y las partes transparentes recortaban lo que se pinta despues (sombras de mazmorra).
typedef unsigned int u32; typedef unsigned char u8;
#define V(a) (*(volatile u32*)(a))
#define MODO V(V(V(0x764298)+0x38)+4)
extern void dibuja(u32,int,int,const void*),alfa(int,int,int),prof(int,int,int); extern int LOGF(const char*,...);
__attribute__((section(".s.0"),used)) void doble(u32 pr,int n,int ty,const void*ix){
    u32 t=V(0x939064),ref=((t>>4)&255)*2,f=(t>>1)&7;
#ifdef DIARIO
    static const char F[] __attribute__((section(".t.r")))="DOB pr%lx n%d t%lx a%lx tex%lx ix %u %u %u %u %u %u %u %u %u %u %u %u\n"; const unsigned short*q=ix;
    if((V(0x939048)&127)==0&&n<=60) LOGF(F,pr,n,t,V(0x939060),V(0x93b570+0x1c),q[0],q[1],q[2],q[3],q[4],q[5],q[6],q[7],q[8],q[9],q[10],q[11]);
#endif
    if(MODO!=11||!(t&1)||((t>>12)&3)!=1||f<5||f>6||!V(0x93b570+0x38)||!V(0x93b570+0x48)||ref<4){ dibuja(pr,n,ty,ix); return; }
    if(ref>255) ref=255;
    alfa(1,7,ref); dibuja(pr,n,ty,ix);
    alfa(1,4,ref); prof(1,*(const u8*)(0x4af008+8+((t>>17)&3)),15); dibuja(pr,n,ty,ix);
    V(0x93d568-0xb9c)=0;   // que el siguiente dibujo vuelva a poner su estado
}
