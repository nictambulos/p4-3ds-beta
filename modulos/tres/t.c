// Modo 3D (solo New 3DS y solo con el deslizador subido): el ojo derecho repite la misma lista de dibujo del izquierdo.
// La CPU arma el cuadro una sola vez; los programas 3D de la GPU suman c88*w + c89 a la posicion (los menus y textos no se mueven).
typedef unsigned u32; typedef unsigned short u16; typedef unsigned char u8;
#define U __attribute__((used,noinline))
typedef struct{ u32*ent; u16 max,num,cur,ult; } COLA;
#define Q ((volatile COLA*)0x988748)
#define NE 72
typedef struct{ u32 lis[2][16]; u32 est,puesto,i0; float v,foco; } T;
extern void*lineal(u32),*pide(u32); extern void mete(volatile COLA*,u32*),pasa(void*,u32,u32,u32); extern void restaura(int);
#define P (*(T*volatile*)PT)
#define MODO (*(volatile u8*)0x98992b)
#define SU (*(volatile u32*)0x98eca0)
// La Old 2DS no tiene pantalla de 800 puntos: solo mostraba la mitad izquierda estirada. Ahi se dibuja igual y la GPU lo reduce a 400 al pasarlo a pantalla.
#define DOS (*(volatile u32*)DOSDS)
extern int cfgabre(void); extern void cfgcierra(void); extern int pregunta(u32);
U int modelo(void){                                                            // al crear la pantalla: 1 = Old 2DS
#ifdef FORZA2DS
    DOS=1; return 1;
#endif
    u32*c; int v=0; if(cfgabre()>=0){ __asm__("mrc p15,0,%0,c13,c0,3":"=r"(c)); c+=32; c[0]=0x00050000; if(pregunta(*(u32*)0x98cddc)>=0&&(int)c[1]>=0) v=(c[2]&0xff)==3; cfgcierra(); }
    DOS=v; return v;
}
static void lista(T*t,int ojo,float s){
    u32*d=t->lis[ojo],e[8]; int i; union{ float f; u32 u; } a,b; a.f=s; b.f=-s*t->foco;
    for(i=0;i<12;i++) d[i]=0;
    d[0]=0x80000058; d[1]=0x000f02c0; d[3]=0x807f02c1; d[5]=a.u; d[9]=b.u;      // c88=(0,s,0,0) c89=(0,-s*foco,0,0)
    d[12]=d[14]=0x12345678; d[13]=d[15]=0x000f0010;
    for(i=0;i<8;i++) e[i]=0; 
    e[0]=0x01000101; e[1]=(u32)d; e[2]=64; e[7]=1; mete(Q,e);
}
U void empieza(void){                                                          // principio del cuadro: la cola anterior ya termino
    T*t=P; float v=0; int i; u32*n;
    if(!t){ t=lineal(sizeof(T)); if(!t) return; for(i=0;i<(int)(sizeof(T)/4);i++) ((u32*)t)[i]=0; P=t; }
    if(*(volatile u8*)0x1ff80030>5&&SU) v=*(volatile float*)0x1ff81080;
    if(!(v>.04f)) v=0;
    if(v>0&&Q->max<NE){ if(!Q->num&&(n=pide(NE*32))){ Q->ent=n; Q->max=NE; } else v=0; }
    t->est=0; if(v==0||DOS){ MODO=DOS?0:2; if(!t->puesto){ t->puesto=1; lista(t,0,0); } return; }
    { float c=*(volatile float*)CERCA*.85f; if(!(c>60&&c<4000)) c=t->foco>1?t->foco:350; t->foco+=(c-t->foco)*(t->foco>1&&c<3*t->foco&&t->foco<3*c?.12f:1.f); *(volatile float*)CERCA=1e9f; }
    MODO=1; t->est=1; t->puesto=0; t->i0=Q->num;
    lista(t,0,v*FUERZA); restaura(1);                                          // estado completo en la lista: al repetirla se parte de cero
    t->v=-v*FUERZA;
}
U void presenta(void*f,u32 pan,u32 ojo,u32 m){                                 // fin del cuadro: izquierdo a pantalla y, detras, el derecho
    T*t=P; u32 n=Q->num,i,j,e[8];
    if(DOS&&!pan) m=(m&~0x3000000u)|0x2000000;
    if(!t||!t->est||pan||n*2+3>NE){ pasa(f,pan,ojo,m); return; }
    m=(m&~0x3000000u)|0x2000000; pasa(f,0,0,m); lista(t,1,t->v);
    for(i=t->i0+1;i<n;i++){ for(j=0;j<8;j++) e[j]=Q->ent[8*i+j]; mete(Q,e); }
    pasa(f,0,1,m); *(volatile u8*)0x988a28=1;
}
