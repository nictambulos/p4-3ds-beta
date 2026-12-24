// particulas de la PS2 (chispas, humo, signos): el port las descartaba por no traer triangulos
typedef unsigned int u32; typedef unsigned short u16; typedef unsigned char u8;
#define V(a) (*(volatile u32*)(a))
#define G_ 0x93b570
typedef struct{ float x,y,z; u32 c; float nx,ny,nz,u,v; } vt;
extern void LOGF(const char*,...);
extern int crudo(int,u32);
extern void inicia(vt*,int,void*,u32), pinta(u32,u16*,int), acaba(void);
#define raiz(x) __builtin_sqrtf(x)
static __attribute__((noinline,section(".t.1"))) float seno(float x){
    if(x>3.1415927f) x-=6.2831853f; if(x>3.1415927f) x-=6.2831853f; if(x<-3.1415927f) x+=6.2831853f;
    { float y=1.2732395f*x-.4052847f*x*(x<0?-x:x); return .225f*(y*(y<0?-y:y)-y)+y; } }
#define coseno(r) seno((r)+1.5707963f)
#define PON(s,v) ((void(*)(u32,u32))V(0x887300))(s,v)
#define LEE(s,p) ((void(*)(u32,u32*))V(0x887304))(s,p)
static __attribute__((noinline,section(".t.0"))) void cierra(vt*w,u16*ix,int c,u32 e,u32 geo){
    static const u8 S[] __attribute__((section(".t.r")))={1,10,11,12,20}; u32 g[5],al=V(0x939060); int k;
    for(k=0;k<5;k++) LEE(S[k],&g[k]);
#ifdef DIARIO
    { static const char F[] __attribute__((section(".t.r")))="CHI s%lu e%lx fl%lx b%lx,%lx,%lx prev%lu,%lu,%lu c%08lx mf%lx t%lx mc%lx %lx %lx %lx tx %.16s\n";
      u32 mm=V(geo+0x20),mt; mm=mm?V(mm):0; mt=mm;
      if((V(0x939048)&31)==0) LOGF(F,V(V(V(0x764298)+0x38)+4),e,V(e+0xa8),V(e+0xac),V(e+0xb0),V(e+0xb4),g[1],g[2],g[3],w->c,V(geo+8),mt?V(mt):0,mt?V(mt+4):0,V(0x939060),V(0x939064),V(0x988748+0xfc),mt&&V(mt)?(char*)V(mt)+16:F); }
#endif
    { u32 m=V(geo+0x20); m=m?V(m):0; m=m?V(m):0; m=m?V(m):0; PON(1,m);
    // como en la PS2: pedir la mezcla que ya esta puesta no toca nada (el efecto pudo fijar en crudo sumar=48 o restar=42)
    if(V(e+0xb4)){ if(V(e+0xac)!=g[1]) PON(10,V(e+0xac)); if(V(e+0xb0)!=g[2]) PON(11,V(e+0xb0)); }
    PON(12,1); PON(20,1);
    inicia(w,4*c,0,m?1:0);
    { u32 t=V(0x939064),f=(t>>1)&7;
      if((t&1)&&!f&&((t>>12)&3)==1&&V(G_+0x38)){            // prueba "nunca": solo color, jamas profundidad
        u32 zw; LEE(8,&zw); PON(8,0); crudo(3,t&~0x300fu); pinta(3,ix,6*c); PON(8,zw); crudo(3,t);
      } else if((t&1)&&((t>>12)&3)==1&&(f==5||f==6)&&V(G_+0x38)){  // PS2: lo translucido pinta sin tapar la profundidad; solo lo macizo la escribe
        u32 zw; LEE(8,&zw);
        crudo(3,t&~0x3000u); pinta(3,ix,6*c);
        PON(8,0); crudo(3,(t&~0x300eu)|4u); pinta(3,ix,6*c); PON(8,zw); crudo(3,t);
      } else pinta(3,ix,6*c); }
    acaba();
    for(k=0;k<5;k++) if(k==0||k>2||g[k]!=(k==1?V(e+0xac):V(e+0xb0))) PON(S[k],g[k]);
    crudo(2,al);
    }
}
static __attribute__((noinline,section(".t.2"))) void cuadro(vt*q,u16*ix,int c,const float*P,const float*R,const float*U,const float*uv,u32 col,float sx,float sy,float co,float se){
    int k,j; static const u8 T[] __attribute__((section(".t.r")))={0,1,2,2,1,3};
    for(k=0;k<4;k++,q++){
        float x=(k&1)?sx:-sx,y=(k&2)?-sy:sy,h=x*co-y*se,v=x*se+y*co;
        for(j=0;j<3;j++) (&q->x)[j]=P[j]+R[j]*h+U[j]*v;
        q->c=col; q->u=uv?uv[(k&1)*2]:(float)(k&1); q->v=uv?uv[(k&2)+1]:(float)(k>>1);
    }
    for(k=0;k<6;k++) ix[k]=(u16)(4*c+T[k]);
}
__attribute__((section(".s.0"),used)) void tanque(u32*ctx){
    u32 at=ctx[0],e=V(at+V(0x764700)),fl=V(e+0xa8),st=V(e+0xa4),geo=V(at+0x18),lib; int n=(int)V(e+4),i,k,c=0;
    const float*X=(const float*)0x93b68c,*M=(const float*)(V(at+4)+0x50),*uc=(const float*)(e+0xe0); float R[3],U[3],a,b; vt*w; u16*ix;
    ctx[24]=at; ctx[25]=0;
    if(n<=0||!V(e+0x54)||!geo) return;
    if(n>300) n=300;
    lib=(V(G_+0xc38)+15)&~15u; if(!V(G_+0xc14)||lib+n*(4*36+12)>0x90000) return;
    w=(vt*)(V(G_+0xc14)+lib); ix=(u16*)(w+4*n); V(G_+0xc38)=lib+n*(4*36+12);
    a=1.f/raiz(X[0]*X[0]+X[1]*X[1]+X[2]*X[2]); b=1.f/raiz(X[4]*X[4]+X[5]*X[5]+X[6]*X[6]);
    for(k=0;k<3;k++){ R[k]=X[k]*a*.5f; U[k]=X[4+k]*b*.5f; }
#define F(o) ((const float*)(V(e+(o))+i*(st?st:V(e+(o)+4))))
    for(i=0;i<n;i++){
        const float*p=F(0x54),*s=(fl&4)&&V(e+0x6c)?F(0x6c):0,*uv=(fl&0x80)&&V(e+0x8c)?F(0x8c):(fl&0x80000)?uc:0;
        float P[3],sx=s?s[0]:1.f,sy=s?s[1]:1.f,co=1.f,se=0; u32 col=(fl&2)&&V(e+0x74)?*(const u32*)F(0x74):~0u;
        if(!(col>>24)) continue;
        if((fl&0x20)&&V(e+0x84)){ float r=*F(0x84); co=seno(r); se=-coseno(r); }
        for(k=0;k<3;k++) P[k]=M[k]*p[0]+M[4+k]*p[1]+M[8+k]*p[2]+M[12+k];
        cuadro(w+4*c,ix+6*c,c,P,R,U,uv,col,sx,sy,co,se);
        c++;
    }
    if(!c) return;
    cierra(w,ix,c,e,geo);
}
