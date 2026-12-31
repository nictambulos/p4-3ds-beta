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

// Caras duplicadas (Chie, Yukiko y ~1000 modelos mas): cada triangulo viene dos veces, uno hacia afuera y otro hacia adentro, porque la
// PS2 esconde los que dan la espalda. El port pintaba los dos en el mismo sitio y la copia de adentro (oscura) tapaba boca y nariz.
// Se marca UNA vez por pieza si trae copias (2 bits altos de la cantidad) y solo en esas se esconde la cara de atras.
#ifndef LADO
#define LADO 2
#endif
extern void cara(int);
static __attribute__((noinline)) int copias(const u32*s,const unsigned short*ix,int n){
    u32 t[256]; int i,j; const unsigned char*b=(const unsigned char*)s[1]; for(i=0;i<256;i++) t[i]=0;
    for(i=0;i+2<n;i+=3){ u32 k=0; for(j=0;j<3;j++){ const u32*p=(const u32*)(b+ix[i+j]*16); u32 h=p[0]*0x9E3779B1u^p[1]*0x85EBCA77u^p[2]*0xC2B2AE3Du; h^=h>>15; k+=h*0x27D4EB2Fu; }
        if(k&&t[k>>24]==k) return 1; t[k>>24]=k; }
    return 0;
}
extern void vacia(void*,u32);
// el port arma los triangulos sin respetar el sentido de giro: se endereza cada uno con la normal que trae el modelo (3 bytes en +12)
static __attribute__((noinline)) void orienta(const u32*s,unsigned short*ix,int n){
    int i,k; for(i=0;i+2<n;i+=3){ const float*a=(const float*)(s[1]+ix[i]*16),*b=(const float*)(s[1]+ix[i+1]*16),*c=(const float*)(s[1]+ix[i+2]*16);
        float u[3],v[3],d=0; for(k=0;k<3;k++){ u[k]=b[k]-a[k]; v[k]=c[k]-a[k]; }
        for(k=0;k<3;k++){ int p=k==2?0:k+1,q=p==2?0:p+1; d+=(u[p]*v[q]-u[q]*v[p])*(float)(((const signed char*)a)[12+k]+((const signed char*)b)[12+k]+((const signed char*)c)[12+k]); }
        if(d<0){ unsigned short t=ix[i+1]; ix[i+1]=ix[i+2]; ix[i+2]=t; } }
    vacia(ix,n*2);
}
__attribute__((section(".s.1"),used)) int pieza(u32 pr,int n,int ty,const void*ix,u32*parte){
    const u32*s=(const u32*)V(0x93d568-0xb3c); u32 m=(u32)n>>30; n&=0x3fffffff;
    if(!m){ m=s&&s[1]&&copias(s,(const unsigned short*)ix,n)?2:1; if(m==2) orienta(s,(unsigned short*)ix,n); parte[2]=(u32)n|m<<30; }
    if(m==2) cara(LADO);
    doble(pr,n,ty,ix);
    if(m==2) cara(0);
    return n;
}
