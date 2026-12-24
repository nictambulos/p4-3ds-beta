// PS2: un pixel que no pasa la prueba de alfa puede pintar color SIN tapar la profundidad (AFAIL=FB_ONLY). El port escribia
// la profundidad de todo lo que tuviera alfa>0 y las partes transparentes recortaban lo que se pinta despues (sombras de mazmorra).
typedef unsigned int u32; typedef unsigned char u8;
#define V(a) (*(volatile u32*)(a))
#define MODO V(V(V(0x764298)+0x38)+4)
extern void dibuja(u32,int,int,const void*),alfa(int,int,int),prof(int,int,int); extern int LOGF(const char*,...);
__attribute__((section(".s.0"),used)) void doble(u32 pr,int n,int ty,const void*ix){
#ifdef DIARIO
    { u32*q=(u32*)0x97c000; int k; if(q[0]!=V(0x939048)){ q[0]=V(0x939048); for(k=0;k<256;k++) q[260+k]=k<(int)q[1]?q[3+k]:0; q[1]=0; }
      { static const char F[] __attribute__((section(".t.r")))="ONCE %lu tex%lx al%lx te%lx z%lu ix",G[] __attribute__((section(".t.r")))=" %u %u %u %u %u %u %u %u %u %u %u\n",H[] __attribute__((section(".t.r")))="ONCEV %d %d %d %d uv%d %d\n"; const unsigned short*x=ix; int z;
        if(n==252&&(V(0x939048)&31)==0){ u32*b=((u32*(*)(void))0x481aa0)(); const u8*p=(const u8*)(b[0]+b[2]+0x10000000),*r=(const u8*)(b[0]+b[5]+0x10000000); LOGF(F,V(0x939048),V(0x93b570+0x1c),V(0x939060),V(0x939064),V(0x93b570+0x38)); for(z=0;z<252;z+=11) LOGF(G,x[z],x[z+1],x[z+2],x[z+3],x[z+4],x[z+5],x[z+6],x[z+7],x[z+8],x[z+9],x[z+10]);
          LOGF(G,b[0],b[1],b[2],b[3],b[4],b[5],b[6],b[7],b[8],b[9],b[10]);
          for(z=0;z<60;z++){ const float*f=(const float*)(p+z*16),*g=(const float*)(r+z*12); LOGF(H,z,(int)(f[0]*100),(int)(f[1]*100),(int)(f[2]*100),(int)(g[0]*1000),(int)(g[1]*1000)); } } }
      if(n==(int)q[2]) return; if(q[1]<256) q[3+q[1]++]=n|pr<<16; }
#endif
    u32 t=V(0x939064),ref=((t>>4)&255)*2,f=(t>>1)&7;
    if((t&1)&&!f&&((t>>12)&3)==1&&V(0x93b570+0x38)){   // prueba "nunca" + solo color: brillos que jamas escriben profundidad (recortaban el cuerpo de las sombras)
        alfa(0,1,0); prof(1,*(const u8*)(0x4af008+8+((t>>17)&3)),15); dibuja(pr,n,ty,ix); V(0x93d568-0xb9c)=0; return;
    }
    if(MODO!=11||!(t&1)||((t>>12)&3)!=1||f<5||f>6||!V(0x93b570+0x38)||!V(0x93b570+0x48)||ref<4){ dibuja(pr,n,ty,ix); return; }
    if(ref>255) ref=255;
    alfa(1,7,ref); dibuja(pr,n,ty,ix);
    alfa(1,4,ref); prof(1,*(const u8*)(0x4af008+8+((t>>17)&3)),15); dibuja(pr,n,ty,ix);
    V(0x93d568-0xb9c)=0;   // que el siguiente dibujo vuelva a poner su estado
}
