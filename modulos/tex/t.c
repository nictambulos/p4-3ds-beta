// conversion de texturas 3D: tramado 2x2 al bajar a 16 bits y niveles de detalle con el mismo cuidado
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8; typedef unsigned long long u64;
#define XB ((u8*)0x93c1ac)
#define YB ((u8*)0x93c1b4)
#define SEC(x) __attribute__((section(x),noinline,used))
// desplazamientos por formato (0: 565, 1: 5551, 2: 4444) y posicion
#define P(a,b,c) (u32)((c)<<16|(b)<<8|(a))
static const u32 T[3][4]={{P(1,0,1),P(5,2,5),P(7,3,7),P(3,1,3)},{P(1,1,1),P(5,5,5),P(7,7,7),P(3,3,3)},{P(2,2,2),P(10,10,10),P(14,14,14),P(6,6,6)}};
static inline __attribute__((always_inline)) u32 conv(u32 c,int m){
    u32 r=c&255,g=c>>8&255,b=c>>16&255,a=c>>24; a=a>=128?255:a*2;
    if(m==0) return r>>3<<11|g>>2<<5|b>>3;
    if(m==1) return r>>3<<11|g>>3<<6|b>>3<<1|(a>0x7f);
    return r>>4<<12|g>>4<<8|b>>4<<4|a>>4;
}
#define MODO(f) ((f)[1]?0:(f)[6]?2:1)
SEC(".t") void fila(u8*src,u32*r32,u16*dst,u32*f){
    u32*t=(u32*)f[0x3c/4]; int w=t[3],d4=t[5]==4,W=f[0x24/4]>>2,y=f[0x38/4],m=MODO(f),x; u32*pal=(u32*)((u8*)f+0x260); u16*p16=(u16*)((u8*)f+0x60);
    const u32*o=T[m]+(y&1)*2;
    for(x=0;x<W;x++){
        int q=x<w?x:w-1; u32 i=d4?src[q>>1]>>((q&1)*4)&15:src[q],v;
        if(r32){ u32 c=pal[i]; r32[x]=c; v=conv(__builtin_arm_uqadd8(c,o[x&1]),m); } else v=p16[i];
        dst[(x>>3)*64+XB[x&7]]=v;
    }
}
SEC(".t") void niveles(u8*t,u32*s,u16*base,u32*f){
    int w=f[0x24/4]>>2,h=f[0x50/4],m=MODO(f),l,x,y; u32 tam=*(u32*)(t+0x10)>>4,off=0;
    for(l=1;l<=t[0x22];l++){
        off+=tam>>(2*(l-1)); int W=w; w>>=1; h>>=1; if(!w||!h) break;
        u16*d=(u16*)((u8*)base+off); u32*n=s,*q=s;
        for(y=0;y<h;y++,q+=2*W){ const u32*o=T[m]+(y&1)*2;
            u16*fd=d+(y>>3)*(w>>3)*64+YB[y&7];
            for(x=0;x<w;x++){
                u32 a=q[2*x],b=q[2*x+1],c=q[2*x+W],e=q[2*x+W+1],k=0xff00ff;
                u32 lo=((a&k)+(b&k)+(c&k)+(e&k)+0x20002)>>2&k,hi=((a>>8&k)+(b>>8&k)+(c>>8&k)+(e>>8&k)+0x20002)>>2&k;
                a=lo|hi<<8; *n++=a; fd[(x>>3)*64+XB[x&7]]=conv(__builtin_arm_uqadd8(a,o[x&1]),m);
            }
        }
    }
    *(short*)(t+0x20)=SESGO;
    // ojos y bocas: 4 dibujos apilados en una textura chica (32x64 y 64x128). Al achicarla se mezclaba el dibujo de al lado
    // (en Chie y Yukiko, uno gris sin boca). Se usa siempre el tamano completo, como en la PS2.
    if(f[0x50/4]==2*(f[0x24/4]>>2)&&(f[0x24/4]>>2)<=64) t[0x22]=0;
}
