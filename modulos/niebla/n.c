// niebla por distancia con la unidad de niebla de la 3DS, con los datos que el juego ya calculaba
typedef unsigned int u32;
#define V(a) (*(volatile u32*)(a))
#define E_ 0x93b570
#define CTX ((volatile u32*)0x988748)
#define N ((volatile struct{ u32 col; float ini,a,b; u32 lut[128]; }*)0x98e580)
#define SO ((volatile u32*)0x98e4a0)
extern void matriz_o(const float*,u32*), flecha(u32,u32,u32);
// retratos del ataque combinado: van pegados a la camara (w=35) y median 4:3
__attribute__((noinline,used,section(".r.0"))) void retr(const float*w,u32*l){
    u32 T=V(0x76449c),k; float*X=(float*)0x93b68c,W=X[12]*w[12]+X[13]*w[13]+X[14]*w[14]+X[15];
#ifdef TRAZAR
    { extern void LOGF(const char*,...); static const char Z[] __attribute__((section(".t.r")))="RETR w%d p %d %d %d | %d %d";
      if(T&&V(T+0xb80)&&W>-200.f&&W<200.f&&(V(0x939048)&14)==0) LOGF(Z,(int)(W*100),(int)(w[0]*1000),(int)(w[5]*1000),(int)(w[10]*1000),(int)((X[0]*w[12]+X[1]*w[13]+X[2]*w[14]+X[3])*10),(int)((X[4]*w[12]+X[5]*w[13]+X[6]*w[14]+X[7])*10)); }
#endif
    if(V(0x939054)==1&&T&&(V(T+0xb5c)|V(T+0xb54)|V(T+0xb80)|V(T+0xb84)|V(T+0xb88))&&W>34.f&&W<36.f){
        float g[8],ey=1.06f,ex=1.2f; // filas 0-3: alto (la pantalla va girada); 4-7: ancho
#ifdef KOMAS
        if(V(0x98ec50)){ ex=*(volatile float*)0x98ec50; ey=*(volatile float*)0x98ec54; }
#endif
        for(k=0;k<8;k++){ g[k]=X[k]; X[k]*=k<4?ey:ex; }
        matriz_o(w,l); for(k=0;k<8;k++) X[k]=g[k];
    } else matriz_o(w,l);
}
__attribute__((section(".s.0"),used)) void nmat(const float*w,u32*l){
    volatile u32*x=CTX; u32 on=V(E_+0x50)&&!SO[0]&&(V(0x939064)&255)==0x44; const float*z=(const float*)0x93b6ac,*q=(const float*)0x93b6bc; u32 cam=V(0x8872e0);
    if(on&&cam){
        float a=z[0]*q[0]+z[1]*q[1]+z[2]*q[2],b=a*q[3]-z[3],ini=*(float*)(cam+0x88),k,f,p; u32 c=V(E_+0x54); int i;
        if(!(a>0.f)||!(b>0.f)||ini>=b/a) on=0;
        else if(N->col!=c||N->ini!=ini||N->a!=a||N->b!=b){
            float d=a-N->a,e=b-N->b;
            u32 rec=N->ini!=ini||d>1e-4f*a||d<-1e-4f*a||e>1e-4f*b||e<-1e-4f*b;
            N->col=c; x[0x1a4/4]=(c>>16&255)|(c&0xff00)|(c&255)<<16; x[8]|=0x200;
            if(rec){ N->ini=ini; N->a=a; N->b=b;
                f=b/a; k=1.f/(f-ini); p=0;
                for(i=0;i<=128;i++){
                    float w_=b/((float)i*(1.f/128)+a),v=(f-w_)*k; int s,g; if(v<0)v=0; if(v>1.f)v=1.f;
#ifdef NIEBLA_ESTILO
                    // Curva suave del LUT de niebla de PICA200, sin pasada adicional.
                    v=0.65f*v+0.35f*(v*v*(3.f-2.f*v));
#endif
                    if(i){ s=(int)(p*2047.f); g=(int)(v*2047.f)-s; N->lut[i-1]=(u32)s<<13|((u32)g&0x1fff); }
                    p=v;
                }
                x[0x1a8/4]=(u32)N->lut; x[8]|=0x20000;
            }
        }
    }
    { u32 m=(x[0x19c/4]&~0x10007u)|(on?5:0); if(m!=x[0x19c/4]){ x[0x19c/4]=m; x[8]|=0x200; } }
    retr(w,l);
}
// dibujos planos (menus, textos): sin niebla
__attribute__((section(".s.1"),used)) void plano(u32 a,u32 b,u32 c){
    volatile u32*x=CTX; if(x[0x19c/4]&7){ x[0x19c/4]&=~7u; x[8]|=0x200; } flecha(a,b,c);
}
