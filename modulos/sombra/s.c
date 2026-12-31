// sombra real: vuelve a dibujar el modelo aplastado sobre el piso, en negro translucido
typedef unsigned int u32; typedef unsigned char u8;
#define SEC __attribute__((section(".s"),used,noinline))
#define G ((volatile struct{ u32 on; float kx,kz,h; float m[16]; u32 cu,n,at; float dy; }*)0x98e4a0)
#define CTX ((volatile u32*)0x988748)
extern void a_lista(void*,void*), corre(void*); 
extern void matriz_o(const float*,u32*), malla(u32,u32,u32,u32), uniforme_o(u32,float,float,float,float);
extern void disco(u32,u32*);
extern void asiento(void*,u32*);
SEC void sombra(u32 ctx,u32*o){
    u32*m=(u32*)o[4]; const float*d=0; u32 n[12],f; int i; float y;
    if(!m||!(m[0xd8/4]&0x1000)) return;
    if(((unsigned short*)o)[5]==1&&o[0x44/4]) d=(const float*)(((u32*)o[0x44/4])[1]+0x30);
    #ifndef SINCORTE
    { // personaje entero fuera de la camara (con 160 de margen por los lados): ni sombra redonda ni silueta. No se ve ninguna diferencia
        const float*c=(const float*)0x93b6bc,*q=(const float*)m+12; float w=c[0]*q[0]+c[1]*q[1]+c[2]*q[2]+c[3],x=c[-12]*q[0]+c[-11]*q[1]+c[-10]*q[2]+c[-9]; if(x<0) x=-x;
        #ifdef CUENTA
        *(volatile u32*)0x98e4fc+=1; if(w<-160||x>1.35f*w+160) *(volatile u32*)0x98e500+=1;
        *(volatile float*)0x98e504=w; *(volatile float*)0x98e508=x;
        #endif
        if(w<-160||x>1.35f*w+160) return;
        #ifdef CERCA
        if(w>40&&(w<*(volatile float*)CERCA)) *(volatile float*)CERCA=w;   // personaje mas cercano: ahi enfoca el modo 3D
        #endif
    }
    #endif
    i=((unsigned short*)o)[5]; if((i==3||i==4)&&o[0x50/4]&&((u32*)o[0x50/4])[1]){ // los demas: silueta solo de cerca y hasta 4 por cuadro; si no, la redonda
        const float*c=(const float*)0x93b6bc,*q=(const float*)m+12; u32 k=*(volatile u32*)0x939048;
        if(G->cu!=k){ G->cu=k; G->n=0; }
        if(c[0]*q[0]+c[1]*q[1]+c[2]*q[2]+c[3]>LEJOS||G->n>=4){ disco(ctx,o); return; }
        G->n++;
    }
    G->kx=.35f; G->kz=.3f;
    if(d){ y=d[1]; if(y<0){ float a=d[0]/y,b=d[2]/y,l=a*a+b*b; if(l<.7f){ G->kx=a; G->kz=b; } else { y=__builtin_sqrtf(.7f/l); G->kx=a*y; G->kz=b*y; } } }
    for(i=0;i<12;i++) n[i]=0;
    G->h=((float*)m)[13]; f=m[0xd8/4]; m[0xd8/4]=f|4;
    G->on=1; G->at=0; G->dy=2.f; a_lista(n,m); corre(n); asiento(n,m);
    if(!(f&4)) m[0xd8/4]&=~4;
}
SEC void matriz(const float*w,u32*l){
    if(G->on){ int i; float kx=G->kx,kz=G->kz,h=G->h; volatile float*q=G->m;
        for(i=0;i<16;i+=4){ float y=w[i+1]; if(i==12) y-=h; q[i]=w[i]-kx*y; q[i+1]=i==12?h+G->dy:0; q[i+2]=w[i+2]-kz*y; }
        l[0x6c/4]=0; *(volatile u32*)0x93ca8c=0; w=(const float*)q; }
    matriz_o(w,l);
}
SEC void uniforme(u32 u,float r,float g,float b,float a){ if(G->on){ r=g=b=0; a*=FUERZA; } uniforme_o(u,r,g,b,a); }
#define SEB __attribute__((section(".b"),used,noinline))
#define SEA __attribute__((section(".a"),used,noinline))
// pasada 1: silueta en el piso. 2: otra a la altura del asiento, solo si esta sentado
SEB void dibuja(u32 a,u32 b,u32 c,u32 d){
    volatile u32*x=CTX; u32 s[6],p=G->on,z;
    if(!p){ malla(a,b,c,d); return; }
    #define Q(i,o,v) s[i]=x[(o)/4]; x[(o)/4]=(v)
    z=x[0xfc/4]&~0x1000u;
    Q(0,0xe4,0x360625); Q(1,0xf0,0x1861); Q(2,0xf4,0xff00ff21); Q(3,0xf8,0x300); Q(4,0xfc,z); Q(5,0x104,0x1760000);
    x[8]|=16; malla(a,b,c,d);
    x[0xe4/4]=s[0]; x[0xf0/4]=s[1]; x[0xf4/4]=s[2]; x[0xf8/4]=s[3]; x[0xfc/4]=s[4]; x[0x104/4]=s[5]; x[8]|=16;
}
#define Y(k) (((float*)(H[2]+64*(k)))[13])
__attribute__((section(".c"),used,noinline)) void pasa(volatile u32*n,u32*m,int i){ int j; for(j=0;j<12;j++) n[j]=0; G->on=i; G->dy=0; a_lista((void*)n,m); corre((void*)n); }
SEA void asiento(void*n,u32*m){
    u32 o=*(volatile u32*)0x886494,*H=0; int p; float r=G->h;
    if(o&&G->at) H=*(u32**)(G->at+o);
    if(H&&H[1]>20) for(p=1;p<5;p++){
        float c=Y(p+3),t=c-Y(p+1),u=c-Y(p+8);
        if(t>-1&&t<1&&u>-5&&u<5&&c-r>25){ // cadera
            if(c-Y(p+4)<14&&c-Y(p+9)<14&&Y(p+4)-Y(p+5)>18){ G->h=c-ALTO; pasa(n,m,2); }
            break; } }
    G->on=0;
}
__attribute__((naked,used,section(".c"))) void captura(void){ __asm__("ldr r3,=0x98e4a0\n ldr r2,[r3]\n cmp r2,#1\n bne matriz\n ldr r2,=0x886494\n ldr r2,[r2]\n ldr r2,[r5,r2]\n cmp r2,#0\n strne r5,[r3,#0x58]\n b matriz\n .ltorg"); }
