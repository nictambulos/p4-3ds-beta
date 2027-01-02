// Pelea al estilo de "Persona 4.5 Retaped": perilla amarilla con los botones directos en vez de la rueda de ordenes
// y menu de habilidades amarillo con iconos, costo, debilidad e informacion.
// Los dibujos son propios (pelea_*.lz y menu_*.lz, hechos con arte/pelea). Solo cambia lo que se ve y como se elige:
// las ordenes, los costos y las debilidades los sigue llevando el juego.
#include "menu_piezas.h"
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned u32;
#define U __attribute__((used))
#define NI __attribute__((noinline))
#define I(a) (*(volatile int*)(a))
#define H(a) (*(volatile u16*)(a))
#define F(a) (*(volatile float*)(a))
extern u32 teclas(void); extern int mueve(int nodo); extern int permite(int u,int,int orden,int signo);
extern void*lineal(u32); extern void limpia(void*,u32); extern void dos_d(void); extern const u8 LZ[],LM[];
extern int aplana(int mundo,float*xy); extern void avisa0(int A,int q); extern int vidamax(int st),spmax(int st); extern const u8*nombre(int o),*corto(int o); extern void marca0(int,int,int),bl0(int,int,int,float*),bl1(int,int,int,float*),bl2(int,int,int,float*),bl3(int,int,int,float*);
extern int turno(void); extern void marco0(int,int,int,int,int,float,float),mascara0(int,int,int,int,float,float),nieve0(int,int,int,int,float,float); extern void cara_a(int,int,int,float,float),cara_b(int,int,int,float,float),cara_c(int,int,int,float,float);
extern int grupo(int id); extern int costo(int st,int id),sirve(int st,int id),elem(int st,int id),afin(int st,int el),sabido(int ene,int el),ficha(int quien);
#define PV(a) ((u32)(a)-0x8000000u<0x8000000u)
#define BTL I(0x76449c)
#define LEE(z) ((u32)(z)-0x100000u<0x890000u||PV(z)||(u32)(z)-0x30000000u<0x8000000u)
#define ESTADO(a,b) ((int(*)(int,u32))I(0x887300))(a,(u32)(b))
#define TRIOS(v,n,i,m) ((int(*)(int,float*,int,const u16*,int))I(0x887314))(3,v,n,i,m)
enum{A=1,B=2,SEL=4,STA=8,DER=0x10,IZQ=0x20,R=0x100,LL=0x200,X=0x400,Y=0x800};
typedef struct{ u16 x,y,w,h; short cx,cy; } PZ;                                  // pieza de la perilla: lugar en la lamina y centro en octavos de punto
typedef struct{ u32 mg; u16 w,h; u32 n,z; PZ p[16]; } LAM;
#define NT 4
typedef struct{ u16 x,y,w,h; short cx,cy; u8 t,dy,av,_; } PM;                       // pieza del menu: textura, texeles por punto a lo alto, avance de la letra
typedef struct{ u32 mg; u16 nt,np,esp,_; struct{ u16 w,h,f,b; u32 z,_; } t[NT]; PM p[1]; } LAMM;
typedef struct{ u32 ras[8],ent[16]; } TX;                                          // textura prestada a la tabla del juego
#define NQ 48
typedef struct{
  TX t[1+NT]; int puesta,nq;                                                        // 0 perilla, 1 panel, 2 dibujos, 3 letras, 4 marco
  u32 cua,ini,ult,viva,ant,tapa,pulso,orden,sel,pasa; float giro;                   // cua: vueltas del lector de teclas (60 por segundo)
  u32 mini,mult,mviva,mcam; int msel,mP; u8 debil[16];                              // menu de habilidades
  int tipo,obj,tar; u32 oini,oult,apun,aini;                                                        // enemigo marcado
  int nca,act,due[8]; float cx[8],cy[8],cs[8]; u32 hay;                                                 // caras del grupo: lugar y tamano actuales
  u16 idx[6*NQ]; float v[64*NQ];
} M;
#define MM (*(M*volatile*)0x98ec60)
#define FALLO I(0x98ec64)
#define TAB ((u32*)0x93fb64)
#define LP ((const LAM*)LZ)
#define LQ ((const LAMM*)LM)
#define VIVO(m) ((m)->viva&&(m)->cua-(m)->ult<=10)
#define MVIVO(m) ((m)->mviva&&(m)->cua-(m)->mult<=10)
static NI const u8*abre(const u8*s,u32 n,u8*d){   // LZ4
  const u8*f=s+n,*q; u32 t,l,m;
  while(s<f){ t=*s++; l=t>>4; if(l==15) do l+=m=*s++; while(m==255); while(l--) *d++=*s++; if(s>=f) break;
    q=d-(s[0]|s[1]<<8); s+=2; l=(t&15)+4; if(l==19) do l+=m=*s++; while(m==255); while(l--) *d++=*q++; }
  return f;
}
static NI void arma(TX*t,u32 dat,u32 w,u32 h,u32 f,u32 n){
  t->ras[3]=w; t->ras[4]=h; t->ent[0]=(u32)t->ras; t->ent[3]=dat; t->ent[4]=n<<4|f; t->ent[5]=h|w<<16; t->ent[6]=0x2206; t->ent[9]=0x01010100; *(float*)&t->ent[11]=*(float*)&t->ent[12]=1.f;
}
static NI M*carga(void){
  M*m=MM; u32 i,n,k; u8*b,*c; const u8*s; if(m||FALLO) return m;
  n=LP->w*LP->h*4; for(i=0;i<NT;i++) n+=LQ->t[i].w*LQ->t[i].h*LQ->t[i].b;
  if(!(b=lineal(n+sizeof(M)))){ FALLO=1; return 0; }
  m=(M*)(b+n); for(i=0;i<sizeof(M)/4;i++) ((u32*)m)[i]=0;
  c=b; k=LP->w*LP->h*4; abre(LZ+16+LP->n*sizeof(PZ),LP->z,c); arma(m->t,(u32)c,LP->w,LP->h,0,k); c+=k;
  for(s=(const u8*)(LQ->p+LQ->np),i=0;i<NT;i++){ k=LQ->t[i].w*LQ->t[i].h*LQ->t[i].b; s=abre(s,LQ->t[i].z,c); s=(const u8*)((u32)(s+3)&~3u); arma(m->t+1+i,(u32)c,LQ->t[i].w,LQ->t[i].h,LQ->t[i].f,k); c+=k; }
  limpia(b,n); for(i=0;i<NQ;i++){ static const u8 o[6]={0,1,2,1,3,2}; for(k=0;k<6;k++) m->idx[i*6+k]=i*4+o[k]; }
  m->puesta=-1; MM=m; return m;
}
static NI float seno(float a){ while(a>3.14159265f) a-=6.2831853f; while(a<-3.14159265f) a+=6.2831853f; float s=1.27323954f*a-.405284735f*a*(a<0?-a:a); return s+.225f*(s*(s<0?-s:s)-s); }
// ---- cuadros por tandas: se juntan los de una misma textura y salen en un solo pedido
#define CORRE I(0x98e520)   // corrimiento que el modo ancho aplica a lo plano: -80 = coordenadas de pantalla completa
static NI void saca(M*m){ int n=m->nq,a=CORRE; m->nq=0; if(n){ CORRE=0xc2a00000; TRIOS(m->v,n*4,m->idx,n*6); CORRE=a; } }
static NI void usa(M*m,int k){   // k<0: suelta la textura
  int q=m->puesta; u32*c; if(q==k) return; saca(m);
  if(q>=0){ ESTADO(1,0); c=TAB+(((u32)m->t[q].ras>>4)&0x3ff); *c=m->t[q].ent[13]; }
  m->puesta=k; if(k<0) return;
  c=TAB+(((u32)m->t[k].ras>>4)&0x3ff); m->t[k].ent[13]=*c; *c=(u32)m->t[k].ent; ESTADO(1,m->t[k].ras);
}
static NI float*mete(M*m){ if(m->nq>=NQ) saca(m); return m->v+64*m->nq++; }
static NI void vert(float*q,float x,float y,float u,float v,u32 c,float al){   // x,y en puntos de pantalla (400x240)
  q[0]=x*2.f; q[1]=y*(448.f/240.f); q[2]=F(0x8872f8); q[3]=q[6]=1.f; q[4]=u; q[5]=v; q[7]=0; q[8]=c>>24; q[9]=c>>16&255; q[10]=c>>8&255; q[11]=(c&255)*al;
}
typedef struct{ float x,y,e,cs,sn,al; } POS;                                      // apoyo, escala, giro y transparencia del conjunto
static NI void pone(M*m,const POS*p,float cx,float cy,float w,float h,const float*uv,u32 c){
  float*q=mete(m); int i; for(i=0;i<4;i++){ float x=p->e*(cx+(i&1?w:-w)),y=p->e*(cy+(i&2?h:-h)); vert(q+16*i,p->x+p->cs*x-p->sn*y,p->y+p->sn*x+p->cs*y,uv[i&1?2:0],uv[i&2?3:1],c,p->al); }
}
// ---- perilla
static NI void pon(M*m,int k,float ox,float oy,float e,float s,float g,float luz,float alfa){
  const PZ*p=LP->p+k; float iw=1.f/LP->w,ih=1.f/LP->h,uv[4]={p->x*iw,p->y*ih,(p->x+p->w)*iw,(p->y+p->h)*ih}; u32 l=luz*255.f; POS o={ox,oy,e,1.f,0,alfa}; float cx=p->cx*.125f,cy=p->cy*.125f;
  if(g){ o.cs=seno(g+1.5707963f); o.sn=seno(g); }
  usa(m,0); pone(m,&o,cx,cy,p->w*.25f*s,p->h*.25f*s,uv,l<<24|l<<16|l<<8|255);
}
enum{BASE,MANGO,LET,BOT=LET+5,PIS=BOT+5};
static const signed char CAR[8]={PIS,PIS+1,LET+4,LET+3,LET,LET+2,LET+1,PIS+2};   // letrero de cada orden de la rueda
static const u8 ORD[8]={10,4,7,1,2,5,3,6};                                          // orden del juego en cada lugar de la rueda
static const float ANG[8]={0,0,1.606f,0,-1.395f,0,.615f,0};                         // giro de la perilla al marcar con la cruceta
#define OX 317.f
#define OY 185.f
#define OP 232.f     // renglon de pistas de abajo
static NI M*pelea(int P,int n){ return PV(BTL)&&I(P+0x38)==P+n&&H(P)==1&&!(I(BTL+0xc)&0x10000)?carga():0; }
#define RUEDA 0x40
#define HABIL 0x74
static NI M*enlista(int P){   // 0 habilidades, 1 objetos
  M*m=0; int k; if(H(P+2)!=2) for(k=0;k<2;k++) if((m=pelea(P,HABIL+0x34*k))!=0){ if(m->tipo!=k) m->mviva=0; m->tipo=k; break; } return m; }
static int puede(int u,int P,int i){ return permite(u,0,ORD[i],0)&&(i!=6||*(short*)(P+0x5a6)>0); }
static int apunta(int P); static void accion(M*m,int P);
U int sinfranja(int nodo,int P){ return pelea(P,RUEDA)||enlista(P)||apunta(P); }
// En lugar de la rueda. Devuelve 0 si toca lo de siempre (submenus, analisis...).
U int perilla(int nodo,int P){
  M*m=pelea(P,RUEDA); int u,i,s; u32 t; float e,g,x=5.f,no[8]; if(!m){ if(!MM) return 0; MM->viva=0; if(apunta(P)){ accion(MM,P); return 1; } { int t=I(P+0x38)-P; return PV(BTL)&&(t==HABIL||t==HABIL+0x34)&&!(I(BTL+0xc)&0x10000); } }   // el disco viejo no se despide
  t=m->cua; if(!m->viva||t-m->ult>30){ m->ini=t; *(int*)(nodo+2)=0x30000; m->giro=-2.6f; m->sel=0; m->orden=m->pasa?6:0; m->pasa=0; } m->viva=1; m->ult=t; t-=m->ini; *(short*)(P+0x14)=0;
  s=H(nodo+4)&7; u=I(P+0x178); e=t<8?.64f+.06f*t:t<12?1.05f:1.f; g=ANG[s]; m->giro+=(g-m->giro)*.38f; if(m->giro-g<.01f&&g-m->giro<.01f) m->giro=g;
  for(i=0;i<8;i++) no[i]=puede(u,P,i)?1.f:.42f;
  dos_d();
  pon(m,BASE,OX,OY,e,1.f,0.f,1.f,1.f); pon(m,MANGO,OX,OY,e,1.f,m->giro,1.f,1.f);
  for(i=0;i<5;i++) pon(m,BOT+i,OX,OY,e,1.f,0.f,1.f,1.f);
  for(i=2;i<7;i++) if(i!=s) pon(m,CAR[i],OX,OY,e,1.f,0.f,no[i],1.f);
  if(s>1&&s<7) pon(m,CAR[s],OX,OY,e,s==3?1.f:1.14f,0.f,no[s],1.f);
  for(i=0;i<4;i++){ int o=i==2?7:i; pon(m,PIS+i,x,OP,1.f,o==s?1.1f:1.f,0.f,i==3?1.f:no[o],t<8?.2f+.1f*t:1.f); x+=LP->p[PIS+i].cx*.25f+1.f; }
  usa(m,-1); dos_d(); return 1;
}
// ---- menu amarillo
static NI void pieza(M*m,int k,float x,float y,float ex,float ey,u32 c,float al){   // pieza k apoyada en x,y
  const PM*p=LQ->p+k; float iw=1.f/LQ->t[p->t].w,ih=1.f/LQ->t[p->t].h,uv[4]={p->x*iw,p->y*ih,(p->x+p->w)*iw,(p->y+p->h)*ih}; POS o={x,y,1.f,1.f,0,al};
  usa(m,1+p->t); pone(m,&o,p->cx*.125f*ex,p->cy*.125f*ey,p->w*.25f*ex,p->h*(p->dy==1?.5f:.25f)*ey,uv,c);
}
static NI void banda(M*m,float x0,float y0,float x1,float y1,float x2,float y2,float x3,float y3,u32 c,float al){   // cuadrilatero liso (0-1 arriba, 2-3 abajo) con los filos de arriba y abajo suavizados
  const PM*p=LQ->p+S_liso; float u=(p->x+p->w*.5f)/LQ->t[1].w,v=(p->y+p->h*.5f)/LQ->t[1].h,*q; usa(m,2);
  q=mete(m); vert(q,x0,y0,u,v,c,al); vert(q+16,x1,y1,u,v,c,al); vert(q+32,x2,y2,u,v,c,al); vert(q+48,x3,y3,u,v,c,al);
  q=mete(m); vert(q,x0,y0-1.f,u,v,c,0); vert(q+16,x1,y1-1.f,u,v,c,0); vert(q+32,x0,y0,u,v,c,al); vert(q+48,x1,y1,u,v,c,al);
  q=mete(m); vert(q,x2,y2,u,v,c,al); vert(q+16,x3,y3,u,v,c,al); vert(q+32,x2,y2+1.f,u,v,c,0); vert(q+48,x3,y3+1.f,u,v,c,0);
}
static NI float texto(M*m,const POS*o,const u8*s,int n,u32 c){   // escribe hasta n letras (se para en \0 o \n); c=0: solo mide
  float x=0; int k; POS p=*o; p.e=1.f;
  while(n-->0&&(k=*s++)&&k!='\n'){
    if(k>=0xf0){ s+=(k&15)*2-1; continue; }
    if(k==' '){ x+=LQ->esp*.125f; continue; }
    if(k&0x80){ k=*s++; k=k>=0xdf&&k<=0xee?94+k-0xdf:k==0x87?110:'-'-33; } else if(k<8) k+=0; else if(k>32&&k<127) k-=33; else continue;
    const PM*g=LQ->p+GLI+k; if(c){ float iw=1.f/512,ih=1.f/256,uv[4]={g->x*iw,g->y*ih,(g->x+g->w)*iw,(g->y+g->h)*ih}; p.e=o->e; usa(m,3); pone(m,&p,x+g->cx*.125f,g->cy*.125f,g->w*.25f,g->h*.25f,uv,c); }
    x+=g->av*.125f;
  }
  return x*o->e;
}
static NI void cifra(M*m,float x,float y,int v,u32 c,float al){   // costo centrado en x, con las cifras Barlow
  int d[4],n=0,i; float w=0; if(v<0) v=0; do d[n++]=v%10; while((v/=10)&&n<4); for(i=0;i<n;i++) w+=LQ->p[GLI+111+d[i]].av*.125f; x-=w*.5f;
  while(n--){ const PM*g=LQ->p+GLI+111+d[n]; pieza(m,GLI+111+d[n],x,y,1.f,1.f,c,al); x+=g->av*.125f; }
}
static float suave(int t,int n){ float a; if(t>=n) return 1.f; if(t<0) return 0; a=1.f-(float)t/n; return 1.f-a*a*a; }
static const u8 ICO[20]={S_i11,S_i0,S_i1,S_i2,S_i3,S_i4,S_i7,S_i5,S_i6,S_i8,S_i8,S_i8,S_i8,S_i8,S_i8,S_i8,S_i8,S_i9,S_i10,S_i11};   // por elemento, desde -1
static NI int flojo(int st,int id){   // 1 si algun enemigo en pie es debil a la habilidad y ya se descubrio
  int el=(short)elem(st,id),q,o; if(el<0||el>7||el==5) return 0;
  for(q=I(BTL+0x174);PV(q);q=I(q+0x450)) if((H(q+0x1a)&9)==9&&PV(o=I(q+0x30))&&*(u8*)(o+0xa2)==1&&sabido(H(o+0xa4),el)&&afin(I(o+0xa64),el)&0x8000000) return 1;
  return 0;
}
static NI const u8*ayuda(int f,int id){ int o=I(0x881808+(I(0x63f2b0+4*f)<<5)),h,q;   // f: hoja de ayudas (6 habilidades, las demas por clase de objeto)
  return o&&(h=I(o+4))&&(q=I(h+id*8+0x24))?(const u8*)I(q+0x1c):0; }
#define FILAS 8
#define FICHA(id) (I(0x7642a0)+68*(id))   // objeto: +0 clase, +0x24 habilidad que usa
static const u8 HOJA[6]={0,1,2,4,5,7};
static NI void flecha(M*m,float x,float y,float g,float al){ const PM*p=LQ->p+S_sube; POS o={x,y,.95f,g,0,al}; float iw=1.f/LQ->t[p->t].w,ih=1.f/LQ->t[p->t].h,uv[4]={p->x*iw,p->y*ih,(p->x+p->w)*iw,(p->y+p->h)*ih}; usa(m,1+p->t); pone(m,&o,p->cx*.125f,p->cy*.125f,p->w*.25f,p->h*.25f,uv,0xff3a3cff); }   // g=-1: hacia abajo
// un renglon de la lista: k=0 dibujos, k=1 letras; sel>0: el elegido (y cuanto lleva abierto)
static NI void renglon(M*m,int P,int obj,int i,float x,float y,float sel,float al,int k){
  int st=I(I(I(P+0x178)+0x30)+0xa64),it=H(P+0x1a6+4*i),h=obj?I(FICHA(it)+0x24):H(P+0x194+2*i),tp=obj?3:*(u8*)(I(0x7644a8)+40*h+3); float w; const u8*q; u32 c=sel>0?0x1c2c0aff:0xbefa32ff;
  if(!obj&&sirve(st,h)!=0) al*=.5f;
  if(!k){
    if(sel>0) pieza(m,S_fila,x+74-(1.f-sel)*14.f,y,.86f+.14f*sel,1.f,-1,al<.5f?.5f:1.f);
    pieza(m,S_placa,x+15,y,1.f,1.f,-1,al); pieza(m,ICO[(u32)(1+(short)elem(st,h))%20],x+15.5f,y,1.f,1.f,-1,al);
    if(tp>=1&&tp<=3){ pieza(m,S_pild,x+131,y,.98f,.92f,sel>0?0x9af600ff:0x424246ff,al); if(tp<3) pieza(m,tp==1?S_HP:S_SP,x+134,y+2.6f,1.f,1.f,-1,al); }
    if(!obj&&m->debil[i&15]) pieza(m,S_sello,x-8,y-3.4f,.8f,.8f,-1,1.f); return;
  }
  q=obj?(const u8*)I(0x5e2200+4*it):(const u8*)I(0x764538)+19*h; if(!LEE(q)) return; POS r={x+34,y+3.7f,1.f,1.f,0,al}; w=texto(m,&r,q,24,0); if(w>78) r.e=78/w; texto(m,&r,q,24,sel>0?0xffffffff:0x262010ff);
  if(tp==3){ r.e=1.f; r.x=x+122; texto(m,&r,(const u8*)"x",1,c); cifra(m,x+135,y+4.2f,*(signed char*)(P+0x1a8+4*i),c,al); } else if(tp==1||tp==2) cifra(m,x+127,y+4.2f,costo(st,h),c,al);
}
static int apunta(int P){ return PV(BTL)&&MM&&H(P)==2&&!(I(BTL+0xc)&0x10000); }   // eligiendo a quien
U int habil(int nodo,int P){   // lista de habilidades o de objetos; devuelve 0 para dejar lo de siempre
  M*m=enlista(P); int obj,cla,i,k,n,s,t,c,u,st,sup,id=0,yo,gir,ln; float x,y,al,w,e; const u8*z,*q; if(!m){ if(MM) MM->mviva=0; return apunta(P); }
  I(P+4)&=~4; H(P+0x16)=H(P+0x18)=0; H(P+0x20)=4; H(P+0x22)=10; if(nodo) return 1;
  obj=m->tipo; nodo=P+HABIL+0x34*obj; u=I(P+0x178); st=I(I(u+0x30)+0xa64); n=(short)H(obj?nodo+8:P+0x1a4); s=H(nodo+4); yo=H(st+2);
  t=m->cua; if(!m->mviva||t-m->mult>30){ m->mini=t; m->msel=-1; for(i=0;i<16;i++) m->debil[i]=!obj&&i<n&&flojo(st,H(P+0x194+2*i)); } m->mviva=1; m->mult=t; if(s!=m->msel){ m->msel=s; m->mcam=t; }
  c=t-m->mcam; t-=m->mini; sup=n>FILAS?H(nodo+2):0; if(sup>s) sup=s; if(s>=sup+FILAS) sup=s-FILAS+1; if(sup>n-FILAS) sup=n>FILAS?n-FILAS:0; id=s<n?H(obj?P+0x1a6+4*s:P+0x194+2*s):0; gir=!obj&&yo==1&&puede(u,P,5); m->mP=gir;
  dos_d(); e=suave(t,12);
  // INFO: cinta gris inclinada que entra por la derecha
  x=(1.f-suave(t-4,12))*200.f; pieza(m,S_info,232+x,104.5f,1.f,1.f,-1,1.f); banda(m,200+x,107.6f,266+x,107.6f,200+x,113,266+x,108.4f,0xf4ff08ff,1.f);
  banda(m,196+x,115,400+x,95,196+x,161,400+x,140,0x2c2c2eff,1.f); banda(m,286+x,152,400+x,140.2f,286+x,152.6f,400+x,152.6f,0xf8ff06ff,1.f);
  x=-(1.f-e)*262.f; pieza(m,PAN,x,0,1.f,1.f,-1,1.f); pieza(m,PAL0+obj,-(1.f-suave(t-2,16))*262.f,0,1.f,1.f,0xffb418ff,1.f);
  // barra con la Persona
  y=34.5f; banda(m,x,24,x+190,24,x,45,x+190,45,0x281c08de,1.f); z=obj?corto(I(u+0x30)):(const u8*)I(0x764530)+17*H(ficha(yo)+2); if(!LEE(z)) z=(const u8*)""; POS o={0,0,1.06f,1.f,0,1.f}; w=texto(m,&o,z,20,0); o.x=x+98-(obj?w:w+20)*.5f; o.y=38.6f;
  if(!obj){ pieza(m,S_carta,o.x+5,33.5f,.9f,.9f,-1,1.f); o.x+=17; } if(gir){ float v=seno(m->cua*.1f)*1.2f; pieza(m,S_fi,x+15-v,y,.82f,.82f,-1,1.f); pieza(m,S_L,x+34,y,1.f,1.f,-1,1.f); pieza(m,S_R,x+156,y,1.f,1.f,-1,1.f); pieza(m,S_fd,x+175+v,y,.82f,.82f,-1,1.f); }
  // renglones: primero dibujos y despues letras, para gastar pocos pedidos
  for(k=0;k<2;k++){
    if(k) texto(m,&o,z,20,-1);
    for(i=sup;i<n&&i<sup+FILAS;i++){ int j=i-sup; e=suave(t-3-j,11); renglon(m,P,obj,i,27+3*j-(1.f-e)*70.f,57+17*j,i==s?suave(c,8):0,e,k); }
  }
  if(n>FILAS){ float v=seno(m->cua*.12f); al=suave(t-10,10); if(sup>0) flecha(m,186,57-v,1.f,al); if(sup+FILAS<n) flecha(m,208,176+v,-1.f,al); }   // hay mas arriba o abajo
  // texto de INFO, inclinado como la cinta
  cla=obj&&n?I(FICHA(id)):0; z=!n?0:!obj?ayuda(6,id):(u32)cla<6?ayuda(HOJA[cla],id&255):0; if(LEE(z)){
    x=(1.f-suave(t-4,12))*200.f; for(ln=1,w=0,q=z,i=0;i<200&&*q;i++,q++){ if(*q>=0xf0){ q+=(*q&15)*2-1; continue; } if(*q=='\n'&&q[1]) ln++; }
    POS r={0,0,1.f,.9952f,-.0978f,1.f}; for(q=z,i=0;i<ln&&i<4;i++){ float a=texto(m,&r,q,64,0); if(a>w) w=a; while(*q&&*q!='\n') q+=*q>=0xf0?(*q&15)*2:1; if(*q) q++; }
    if(w>152) r.e=152/w; if(ln>3&&r.e>.86f) r.e=.86f; e=ln>2?ln>3?10.f:12.f:13.f;
    for(q=z,i=0;i<ln&&i<4;i++){ r.x=238-1.1f*i+x; r.y=(ln>2?ln>3?119.f:122.f:ln>1?127.f:132.f)+e*i; texto(m,&r,q,64,0xe8f46eff); while(*q&&*q!='\n') q+=*q>=0xf0?(*q&15)*2:1; if(*q) q++; }
  }
  al=suave(t-6,10); pieza(m,obj?S_qi:S_q,4,212,1.f,1.f,-1,al); pieza(m,S_a,6,228,1.f,1.f,-1,al); pieza(m,S_b,62,228,1.f,1.f,-1,al);
  usa(m,-1); dos_d(); return 1;
}
static NI void accion(M*m,int P){   // eligiendo a quien: abajo queda lo que se va a usar
  int t=I(P+0x38)-P-HABIL,k,n; float e; if(m->cua-m->apun>10) m->aini=m->cua; m->apun=m->cua; e=suave(m->cua-m->aini,9); dos_d();
  if(t==0||t==0x34){ t=t!=0; n=H(P+HABIL+0x34*t+4); for(k=0;k<2;k++) renglon(m,P,t,n,(!t&&m->debil[n&15]?30:16)-(1.f-e)*60.f,207,1.f,e,k); }
  pieza(m,S_a,10,227,1.f,1.f,-1,e); pieza(m,S_b,66,227,1.f,1.f,-1,e); usa(m,-1); dos_d();
}
U int habil1(int nodo,int P){ return habil(0,P); }   // en lugar del disco: dibuja todo
U int habil2(int nodo,int P){ return habil(1,P); }   // en lugar de la lista: nada
// ---- caras del grupo: en fila abajo (la del turno, grande) en vez de la columna de la derecha. El juego las dibuja donde siempre y
// cada punto pasa por x'=x*AF[1]+AF[2], y'=y*AF[3]+AF[4] mientras AF[0] no sea 0 (parche en el punto 0x101488)
#define AF ((volatile float*)0x98ec70)
#define AFI I(0x98ec70)
static NI void encaja(int u,int i,float x,float y){
  M*m=PV(BTL)?carga():0; int q,k,n=0,a=-1,t; float X,s,Y; if(!m||(u32)i>=8) return;
  t=turno(); t=PV(t)?I(t+0x30):0; for(q=I(BTL+0x17c);PV(q)&&n<8;q=I(q+0xa68)) if(I(q+0x9c)&8){ if(q==t) a=n; n++; }
  k=m->viva&&m->cua-m->ult<=10; X=(k?270.f:MVIVO(m)?392.f:374.f)-(n*27.f+(a>=0?18.f:0)); m->nca=n; m->act=a;   // con la perilla a la vista se corren a la izquierda
  for(q=0;q<i;q++) X+=q==a?45.f:27.f; if(i==a){ X+=22.f; s=1.f; Y=191.f; }else{ X+=12.f; s=.68f; Y=198.f; } if(!k&&!MVIVO(m)) Y-=6.f+(i>a&&a>=0?3.f:0);
  if(!(m->hay>>i&1)){ m->hay|=1u<<i; m->cx[i]=X; m->cy[i]=Y; m->cs[i]=s; }
  m->cx[i]+=(X-m->cx[i])*.3f; m->cy[i]+=(Y-m->cy[i])*.3f; m->cs[i]+=(s-m->cs[i])*.3f; s=m->cs[i];
  AF[1]=AF[3]=s; AF[2]=m->cx[i]*2.f-80.f-s*(x+135.f); AF[4]=m->cy[i]*(448.f/240.f)-s*(y+86.f); k=(short)H(u+0xa16); if(k<24) AF[4]+=(24-(k<0?0:k))*9.f; AFI=1;   // al irse o llegar, por abajo
}
// ---- alrededor: marco amarillo inclinado en vez del negro de tele, sin la mascara ni la nieve
static M*hud(void){ return PV(BTL)?carga():0; }
U void marco(int a,int r,int g,int b,int al,float s,float u){
  M*m=hud(); int i; const PM*p=LQ->p+MAR; if(!m){ marco0(a,r,g,b,al,s,u); return; } if(MVIVO(m)) return; if(m->apun&&m->cua-m->apun<20) s=1.f;   // al apuntar tambien se queda
  dos_d(); POS o={200.f,120.f,s<1.f?2.f-s:s,1.f,0,1.f}; usa(m,4);
  for(i=0;i<4;i++,p++){ float uv[4]={p->x*(1.f/512),p->y*(1.f/256),(p->x+p->w)*(1.f/512),(p->y+p->h)*(1.f/256)}; pone(m,&o,p->cx*.125f,p->cy*.125f,p->w*.5f,p->h*.5f,uv,-1); }
  usa(m,-1); dos_d();
}
U void eco(int a,int r,int g,int b,int al,float s,float u){ if(!hud()) marco0(a,r,g,b,al,s,u); }
U void mascara(int a,int b,int c,int d,float s,float u){ if(!hud()) mascara0(a,b,c,d,s,u); }
U void nieve(int a,int b,int c,int d,float s,float u){ if(!hud()) nieve0(a,b,c,d,s,u); }
U void noche(void){ M*m=MM; dos_d(); if(m&&MVIVO(m)){ banda(m,0,0,400,0,0,240,400,240,0x06081096,suave(m->cua-m->mini,12)); usa(m,-1); dos_d(); } }   // con el menu abierto la escena se oscurece, pero no las caras
// ---- enemigo marcado: rombo rojo con el icono del ataque, barra de vida y cartel con el nombre
static NI void tira(M*m,float X,float Y,float cs,float sn,float x0,float x1,float h,u32 a,u32 b){   // franja inclinada con degradado a lo largo
  const PM*p=LQ->p+S_liso; float u=(p->x+p->w*.5f)/LQ->t[1].w,v=(p->y+p->h*.5f)/LQ->t[1].h,*q; int i,k; usa(m,2);
  for(k=0;k<2;k++,h-=.55f,x1-=.3f){ q=mete(m); for(i=0;i<4;i++){ float x=i&1?x1:x0,y=i&2?h:-h; vert(q+16*i,X+cs*x-sn*y,Y+sn*x+cs*y,u,v,i&1?b:a,k?1.f:.45f); } }
}
static void tapa_todo(void){ AF[1]=AF[3]=0; AF[2]=AF[4]=-4000.f; AFI=1; }   // lo del juego sigue corriendo pero no se ve
static NI void blanco(int h,int c,int o,float*s,void(*f)(int,int,int,float*)){
  M*m=hud(); int st,u,id,i,v,x; float X,Y,e,w; u32 t; if(!m||*(u8*)(o+0xa2)!=1){ f(h,c,o,s); return; }
  tapa_todo(); f(h,c,o,s); AFI=0; i=H(c+2); if(!i||i==3) return;
  t=m->cua; if(m->obj!=o||t-m->oult>30){ m->obj=o; m->oini=t; } m->oult=t; t-=m->oini;
  X=(s[0]+80.f)*.5f; Y=s[1]*(240.f/448.f); e=.82f+.7f*(1.f-suave(t,9)); st=I(o+0xa64); u=turno(); id=PV(u)&&H(u+0x6c)?H(u+0x6e):0;
  dos_d(); POS q={X,Y,e,1.f,0,1.f}; const PM*p=LQ->p+S_rombo; float iw=1.f/512,ih=1.f/256,uv[4]={p->x*iw,p->y*ih,(p->x+p->w)*iw,(p->y+p->h)*ih}; usa(m,2); pone(m,&q,p->cx*.125f,p->cy*.125f,p->w*.25f,p->h*.25f,uv,-1);
  x=1+(short)elem(PV(u)?I(I(u+0x30)+0xa64):0,id); pieza(m,ICO[(u32)x%20],X-1.f,Y,1.15f*e/.82f,1.15f*e/.82f,-1,1.f);
  v=vidamax(st); w=v>0?(float)H(st+8)/v:0; if(w>1.f) w=1.f; e=suave(t-3,9); X+=12.5f; Y-=1.5f;
  tira(m,X,Y,.9903f,-.1392f,0,3+48*e,4.9f,0xf80c34ff,0xf80c34ff); tira(m,X,Y,.9903f,-.1392f,-1.5f,1.6f+48*e,3.7f,0x08050cff,0x08050cff); if(w>0) tira(m,X,Y,.9903f,-.1392f,2,2+47*e*w,2.4f,0x78b0ebff,0x2ed4c6ff);
  usa(m,-1); dos_d();
}
U void blanco0(int h,int c,int o,float*s){ blanco(h,c,o,s,bl0); }
U void blanco1(int h,int c,int o,float*s){ blanco(h,c,o,s,bl1); }
U void blanco2(int h,int c,int o,float*s){ blanco(h,c,o,s,bl2); }
U void blanco3(int h,int c,int o,float*s){ blanco(h,c,o,s,bl3); }
// ---- golpe: letrero de debilidad o critico, numero grande y cuanta vida le queda (fallo, bloqueo y lo demas, como siempre)
static NI void danio(M*m,float X,float Y,int v,int t,u32 c,float al){
  int d[5],n=0,k; float w=0; if(v<0) v=-v; do d[n++]=v%10; while((v/=10)&&n<5); for(k=0;k<n;k++) w+=LQ->p[DIG+d[k]].av*.125f; X-=w*.6f;
  for(k=n-1;k>=0;k--){ float a=LQ->p[DIG+d[k]].av*.125f,e; int q=t-(n-1-k); if(q>=0){ e=q<4?1.75f-.55f*suave(q,4):1.2f; pieza(m,DIG+d[k],X+a*.6f,Y-(q<6?(6-q)*1.3f:0)-(n-1-k)*.9f,e,e,c,al); } X+=a*1.2f; }
}
U void aviso(int A,int q){   // q: +0 a quien, +4 donde, +0x10 cuadros, +0x14 estado, +0x18 vida, +0x1c SP, +0x20 clase
  M*m=hud(); int o=I(q),f=H(q+0x20),t; float s[2],X,Y,al=1.f,w,e; if(!m||f&0xc||!(f&0x33)){ avisa0(A,q); return; }
  tapa_todo(); avisa0(A,q); AFI=0; t=I(q+0x10); if(!(H(q+0x14)&1)||!aplana(q+4,s)) return; if(H(q+0x14)&2){ al=1.f-t/6.f; t=24; } else if(t>19) al=(25-t)/6.f; if(al<=0) return;
  X=(s[0]+80.f)*.5f; Y=s[1]*(240.f/448.f); if(X<52&&f&3) X=52; if(X>348&&f&3) X=348; if(Y<50&&f&3) Y=50; dos_d();
  if(f&3){ e=t<5?1.9f-.9f*suave(t,5):1.f+.02f*seno(t*.7f); pieza(m,f&2?DEB:CRI,X,Y-22.f,e,e,-1,al*(t<2?.5f:1.f)); }
  if(*(u8*)(o+0xa2)==1&&t>2){ w=F(o+0xa2c); if(w>1.f) w=1.f; e=suave(t-2,6); tira(m,X-17*e,Y+15.f,.9925f,-.1219f,-2.2f,34*e+2.2f,4.6f,0xf80c34ff,0xf80c34ff); tira(m,X-17*e,Y+15.f,.9925f,-.1219f,-.9f,34*e+.9f,3.4f,0x10101cff,0x10101cff); if(w>0) tira(m,X-17*e,Y+15.f,.9925f,-.1219f,1.f,1.f+32*e*w,1.9f,0x78b0ebff,0x2ed4c6ff); }
  if(f&0x10) danio(m,X,Y,I(q+0x18),t,I(q+0x18)>0?0x9cff78ff:0xffffffff,al);
  if(f&0x20){ X+=f&0x10?14:0; Y+=f&0x10?12:0; danio(m,X,Y,I(q+0x1c),t,I(q+0x1c)>0?0x8ce6ffff:0xe0a0ffff,al); pieza(m,S_SP,X+16,Y+3,1.f,1.f,-1,al); }
  usa(m,-1); dos_d();
}
static int nib(int n){ n&=15; return n&8?n-15:n; }
U void marca(int h,int c,int o,int T){   // T: seleccion de objetivo (T+0xc: a quien apunta, T+0x14: habilidad, T+0x18: cartel del juego)
  M*m=hud(); int st,i,v[3],k; float w,e,x,y; const u8*z; marca0(h,c,o); if(!m) return; m->tar=T; k=I(T+0xc); i=H(c+2);
  if(!PV(k)||I(k+0x30)!=o||*(u8*)(o+0xa2)!=1||i==3||!i||grupo(H(T+0x14))) return;
  dos_d(); st=I(o+0xa64); e=suave(m->cua-m->oini,10); x=66.f-(1.f-e)*40.f; y=27.f; pieza(m,S_cartel,x,y,1.f,1.f,-1,.35f+.6f*e);
  static const float ex[3]={-36.f,-9.f,18.f}; v[0]=nib(*(u8*)(st+0x1c)); if(!v[0]) v[0]=nib(*(u8*)(st+0x1c)>>4); v[1]=nib(*(u8*)(st+0x1d)>>4); v[2]=nib(*(u8*)(st+0x1e)); if(!v[2]) v[2]=nib(*(u8*)(st+0x1d));
  for(i=0;i<3;i++){ float X=x+ex[i],Y=y+15.5f-ex[i]*.1228f; pieza(m,S_e0+i,X,Y,.92f,.92f,v[i]>0?0xfff03cff:v[i]<0?0x78c8ffff:0xa89c9cff,e); if(v[i]) pieza(m,v[i]>0?S_sube:S_baja,X+13.f,Y-1.5f,.72f,.72f,-1,e); }
  z=nombre(o); POS r={0,0,1.12f,.99255f,-.12187f,e}; if(LEE(z)){ w=texto(m,&r,z,24,0); if(w>92){ r.e*=92/w; w=92; } r.x=x+2-w*.5f*.99255f+.5f; r.y=y+3.2f+w*.5f*.12187f; texto(m,&r,z,24,-1); }
  usa(m,-1); dos_d();
}
U void placa_ini(int h,int N){ M*m=MM; if(m&&m->tar&&m->cua-m->oult<=10&&I(N+0x3c)==I(m->tar+0x18)) tapa_todo(); }
U void placa_fin(void){ AFI=0; }
U void cara1(int r,int u,int i,float x,float y){ encaja(u,i,x,y); cara_a(r,u,i,x,y); AFI=0; }
U void cara2(int r,int u,int i,float x,float y){ encaja(u,i,x,y); cara_b(r,u,i,x,y); AFI=0; }
// vida y SP debajo de cada cara (lo del juego se salta en 0x326990 mientras AFI no sea 0): cifras y barras, como en la foto
static NI void numero(M*m,float x,float y,float e,int v,u32 c,float al){   // termina en x
  if(v<0) v=0; do{ const PM*g=LQ->p+GLI+111+v%10; x-=g->av*.125f*e; pieza(m,GLI+111+v%10,x,y,e,e,c,al); }while((v/=10));
}
static NI void barra(M*m,float x,float y,float w,float h,int v,int t,u32 c,float al){
  float r=t>0?(float)v/t:0; if(r>1.f) r=1.f; banda(m,x+h*.3f,y-h*.5f,x+w+h*.3f,y-h*.5f,x-h*.3f,y+h*.5f,x+w-h*.3f,y+h*.5f,0x3c3c40ff,al); w*=r; if(v>0&&w<1.f) w=1.f; if(v>0) banda(m,x+h*.3f,y-h*.5f,x+w+h*.3f,y-h*.5f,x-h*.3f,y+h*.5f,x+w-h*.3f,y+h*.5f,c,al);
}
static NI void vidas(M*m){
  int i,g,o,st,v,t; float al,X,Y; dos_d();
  for(i=0;i<m->nca&&i<8;i++){
    o=m->due[i]; if(!PV(o)) continue; st=I(o+0xa64); v=*(short*)(o+0xa16); al=v>=24?1.f:v<=0?0:v/24.f; X=m->cx[i]; Y=m->cy[i]; g=i==m->act; if(al<=0) continue;
    if(g){ banda(m,X-22,Y+14,X+24,Y+14,X-26,Y+33,X+20,Y+33,0x0a0808e0,al); }else banda(m,X-12.f,Y+9.4f,X+14.5f,Y+9.4f,X-15.f,Y+24.4f,X+11.5f,Y+24.4f,0x0a0808e0,al);
    for(t=0;t<2;t++){
      int a=H(st+8+2*t),b=t?spmax(st):vidamax(st); u32 c=t?0xa6f03cff:0x5ad2faff,n=!t&&a*4<=b?0xff6a50ff:0xffffffff;
      if(g){ float y=Y+22.2f+8.8f*t,k=-1.6f*t; pieza(m,t?S_SP:S_HP,X-19.f+k,y-2.8f,1.f,1.f,-1,al); numero(m,X+4.5f+k,y,.92f,a,n,al); barra(m,X+7+k,y-3.f,14,3.4f,a,b,c,al); }
      else{ float y=Y+16.f+7.f*t,k=-1.2f*t; numero(m,X+1.f+k,y,.74f,a,n,al); barra(m,X+3.f+k,y-2.4f,9,2.6f,a,b,c,al); }
    }
  }
  usa(m,-1); dos_d();
}
U void cara3(int r,int u,int i,float x,float y){ M*m; encaja(u,i,x,y); cara_c(r,u,i,x,y); AFI=0; m=PV(BTL)?MM:0; if(m&&(u32)i<8){ m->due[i]=u; if(i==m->nca-1) vidas(m); } }
// X Persona, Y Objeto, B Defensa, R cambiar de Persona, izquierda Tacticas, SELECT Huir, START Auto. A confirma (Ataque si no se movio nada).
// mazmorra: la palanca C (New 3DS) gira la camara igual que L y R
static u32 camara(u32 k){ u32 o=*(volatile u32*)0x764298; if(k&(3u<<24)&&o&&(o=*(u32*)(o+0x38))&&*(int*)(o+4)==11) k|=k&1u<<24?R:LL; return k; }
U u32 botones(void){
  u32 k=teclas(),n,f; M*m=MM; if(!m) return camara(k); m->cua++; n=k&~m->ant; f=m->ant&~k; m->ant=k;
  if(VIVO(m)&&m->cua-m->ini>3){
    if(n&X) m->orden=5; else if(n&Y) m->orden=7; else if(n&B) m->orden=3; else if(n&R) m->orden=6; else if(n&IZQ) m->orden=2;
    if((k&(SEL|STA))==(SEL|STA)) m->sel=1; else if(!m->sel){ if(f&SEL) m->orden=8; if(f&STA) m->pulso=4; } if(!(k&(SEL|STA))) m->sel=0;
    m->tapa|=k&(X|Y|B|R|IZQ|SEL|STA); }
  else if(MVIVO(m)){ if(n&(LL|R)&&m->mP&&!m->pasa) m->pasa=m->cua; m->tapa|=k&(X|Y|LL|R); }
  m->tapa&=k; n=k&~m->tapa; if(m->sel) n|=k&(SEL|STA);
  if(m->pulso){ m->pulso--; n|=X; }
  if(m->pasa&&MVIVO(m)){ n&=~B; if(m->cua-m->pasa>90) m->pasa=0; else if((m->cua-m->pasa)&4) n|=B; }   // L o R en el menu: sale a la perilla y de ahi a cambiar de Persona
  return n;
}
U int elige(int nodo){ M*m=MM; int o; if(m&&(o=m->orden)){ m->orden=0; if(VIVO(m)){ *(short*)(nodo+4)=o-1; return 2; } } return mueve(nodo); }
