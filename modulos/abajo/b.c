// Pantalla de abajo completa: HOY o MAPA / WIKI / SALTOS / AJUSTES (dibujos y lista de saltos en abajo.bin; wiki en wiki.bin; fotos de los saltos, si estan, en tele.bin)
typedef unsigned char u8; typedef signed char s8; typedef unsigned short u16; typedef short s16; typedef unsigned u32;
extern int sprintf_(char*,const char*,...); extern int arcano(int id); extern u32 pronos(int dia,int hoy);
extern void*abre(const char*,const char*); extern int cierra(void*); extern int salta(void*,int,int); extern u32 lee(void*,u32,u32,void*); extern u32 graba(const void*,u32,u32,void*);
extern void*pide(u32); extern void copia(void*,const void*,u32); extern void vacia(void*,u32); extern u8*pantalla(int,int,u16*,u16*);
extern void toque(u16*); extern int suena(int,int,int,int); extern void hid(void); extern u32 teclas(void);
#define I(a) (*(volatile int*)(a))
#define U __attribute__((used))
#define NI __attribute__((noinline))
static NI u32 reloj(void){ register u32 a __asm__("r0"); __asm__ volatile("svc 0x28":"=r"(a)::"r1","r2","r3","r12","memory"); return a; }   // 268 MHz
extern void*lineal(u32); extern u32 lineal_libre(void);
#define TODO_MAX 1100000u  // vuelta entera del Persona mas grande (1.064.849)
#define VISTA 17874130u
#define TAB I(0x940b74)
#define TOCANDO I(0x940cc0)
#define REDIB I(0x939068)
#define FUERA (*(u16**)0x940d9c)
#define CUADRO I(0x939048)
#define PASOS I(0x940d34)
#define EST ((int*)0x940cd4)     // [1]dia [2]momento [3]dinero [4]piso+1 [5]casilla [19]id del grupo
#define SALTO ((volatile int*)0x939088)     // [0]categoria [1]valor [2]espera
#define SUELTA (!(SALTO[0]==1||(SALTO[0]==4&&SALTO[1]>=3)))   // el salto pedido puede acabar sin decir a donde seguir (ni sitio ni calendario)
#define CAMPO 0x7d2510
#define CEL(x,y) ((u8*)(CAMPO+0x54+(((y)*16+(x))<<4)))
#define C5(r,g,b) ((r)>>3<<11|(g)>>2<<5|(b)>>3)
#define BL 0xffff
#define NG C5(16,14,12)
#define AM C5(255,226,0)
#define RJ C5(232,40,30)
#define NA C5(255,140,0)
#define VE C5(0,170,80)
#define GR C5(70,64,52)
#define GC C5(150,144,128)
#define LH 208
#define LP (320*LH)
#define MW 148
#define MH 182
enum{HOY,AJU,MAPA,TIT,SAL,VACIA=10,WIKI=100};
enum{CH,ME,MI,GD,NU,HU,NF};
enum{S_CARTA=0,S_CLN=23,S_CLB=28,S_INT=33,S_PIP=35,S_MCN=38,S_MCB=43,NS=48};
typedef struct{ u32 pos; u16 id; u8 arc,niv; } FICHA;
typedef struct{ u32 o; s8 x,y; u8 w,h; u16 a,_; } GL;
typedef struct{ u32 o; u16 w,h; } SP;
typedef struct{ u32 o; u16 inc,n; } FU;
typedef struct{ u16 val; u8 f,_; char t1[60],t2[64]; } DEST;
#define NV 72      // vistas por Persona en wiki.bin
typedef struct{
  int listo,en_lam,en_cab,ult,ef,vin; void*h; u32 olam,ocab,ovid; u8*fijo,*lam,*cab;
  int wok,n,sel,todos,cua,vista,tick,ent,ley; void*wh; FICHA*f; u8*buf; u32 mayor; u32 bits[8]; u32 of[NV+1]; u16 pal[256];
  int tok,cat,ucat,pos[6],de,nieve,mant,cuenta,yendo; void*th; u32 trec,tfoto,tn[6],tp[6]; u8*foto; u32 az;
  int ajok; u8 aj[4]; int hm,parte,sal0,tienda,luego,quieto;
  int nada; int ec,ev,et,em,op; u32 vm[2]; int vf,vc; u8*tod; const u8*p; u32 tl,tt,m0,mx,ms; int mn,lento; void *mapcache; int av,suelta;
} EW;
#define W ((EW*)0x98ed00)
_Static_assert(sizeof(EW)<0xc00,"EW pisa la tabla de 0x98f980");
#define SUAVE I(0x98eca0)
#define DIR "sdmc:/3ds/Persona4Port/"
static const char RB[]="rb",WB[]="wb",AJS[]=DIR "ajustes.sav",WIS[]=DIR "wiki.sav",T_D[]="%d",T_DD[]="%d/%d";
static const u8 MES[]={30,31,30,31,31,30,31,30,31,31,28,31};
static const char DIA[]="DOMINGO\0LUNES\0MARTES\0MI\303\211RCOLES\0JUEVES\0VIERNES\0S\303\201BADO", DI3[]="DOM\0LUN\0MAR\0MI\303\211\0JUE\0VIE\0S\303\201B",
 MESN[]="ABRIL\0MAYO\0JUNIO\0JULIO\0AGOSTO\0SEPTIEMBRE\0OCTUBRE\0NOVIEMBRE\0DICIEMBRE\0ENERO\0FEBRERO\0MARZO",
 MOM[]="MADRUGADA\0MA\303\221ANA\0MEDIOD\303\215A\0TARDE\0DESPU\303\211S DE CLASE\0NOCHE",
 ARC[]="LOCO\0MAGO\0SACERDOTISA\0EMPERATRIZ\0EMPERADOR\0HIEROFANTE\0AMANTES\0CARRO\0JUSTICIA\0ERMITA\303\221O\0FORTUNA\0FUERZA\0COLGADO\0MUERTE\0TEMPLANZA\0DIABLO\0TORRE\0ESTRELLA\0LUNA\0SOL\0JUICIO\0MUNDO",
 QUI[]="Equipo de investigaci\303\263n\0Yosuke Hanamura\0Yukiko Amagi\0Margaret\0Kanji Tatsumi\0Ryotaro Dojima\0Rise Kujikawa\0Chie Satonaka\0Nanako Dojima\0El zorro\0Naoto Shirogane\0Club deportivo\0Naoki Konishi\0Hisano Kuroda\0Eri Minami\0Sayoko Uehara\0Shu Nakajima\0Teddie\0Ai Ebihara\0Club cultural\0Equipo de la verdad\0",
 MZ1[]="CASTILLO\0BA\303\221O\0MARUKYU\0VOID QUEST\0LABORATORIO\0CIELO\0MAGATSU\0YOMOTSU\0MUNDO",
 MZ2[]="DE YUKIKO\0DE VAPOR\0STRIPTEASE\0EL VIDEOJUEGO\0SECRETO\0EL PARA\303\215SO\0INABA\0HIRASAKA\0MANDALA";
static NI const char*nth(const char*s,int n){ while(n-->0) while(*s++); return s; }

// ------------------------------------------------------------ dibujo basico (pantalla por columnas, de abajo arriba)
#define COL(x) (FUERA+(x)*240)
static NI int texto(int f,int x,int y,u32 c,const char*s,int anc){ // y = linea base; anc 0 izq, 1 centro, 2 derecha, 3 solo medir
  const u8*B=W->fijo; const FU*F=(const FU*)(B+512+8*NS)+f; const u8*m=B+F->o; const GL*G,*g=(const GL*)(m+256); const char*t=s; int k,q=0,i,j;
  if(anc){ while((k=(u8)*t++)){ if(k==0xc2) k=(u8)*t++; else if(k==0xc3) k=(u8)*t+++64; if(m[k]) q+=g[m[k]-1].a; } q>>=4; if(anc==3) return q; if(anc==1) q>>=1; x-=q; if(F->inc) y+=q>>4; }
  u32 cc=(c|c<<16)&0x07e0f81f; q=0;
  while((k=(u8)*s++)){
    if(k==0xc2) k=(u8)*s++; else if(k==0xc3) k=(u8)*s+++64;
    if(!m[k]) continue;
    G=g+m[k]-1; int gx=x+((q+8)>>4)+G->x, b=239-(y+G->y-(F->inc?q>>8:0)+G->h-1); const u8*a=B+G->o; q+=G->a;
    for(i=0;i<G->w;i++,gx++,a+=G->h){ if((u32)gx>=320) continue; u16*d=COL(gx)+b;
      for(j=0;j<G->h;j++){ u32 v=a[j]; if(!v||(u32)(b+j)>=240) continue; if(v==32) d[j]=c; else { u32 e=(d[j]|d[j]<<16)&0x07e0f81f; e+=(cc-e)*v>>5; e&=0x07e0f81f; d[j]=e|e>>16; } } }
  }
  return x+(q>>4);
}
static NI void rect(int x,int y,int w,int h,u32 c){ int j; if(y+h>240) h=240-y; for(;w-->0;x++) if((u32)x<320){ u16*d=COL(x)+240-y-h; for(j=0;j<h;j++) d[j]=c; } }
static NI void spr(int i,int x,int y){ const SP*s=(const SP*)(W->fijo+512)+i; const u16*p=(const u16*)W->fijo; const u8*b=W->fijo+s->o; int k,j; for(k=0;k<s->w;k++,b+=s->h) if((u32)(x+k)<320){ u16*d=COL(x+k)+240-y-s->h; for(j=0;j<s->h;j++) d[j]=p[b[j]]; } }
static NI void resta(int x0,int x1,int y0,int y1){ // repone la lamina en x0..x1, filas y0..y1 (32..240)
  const u16*p=(const u16*)W->lam; int x,k,a=240-y1,b=240-y0; for(x=x0;x<x1;x++){ u16*d=COL(x); const u8*l=W->lam+512+x*LH; for(k=a;k<b;k++) d[k]=p[l[k]]; } }
static NI void saca(int x0,int x1){ if(W->ef) return; u8*b=pantalla(1,0,0,0); if(!b) return; copia(b+x0*480,COL(x0),(x1-x0)*480); vacia(b+x0*480,(x1-x0)*480); }
static NI void barrido(void){ // cortina en diagonal entre paginas
  u16*b=(u16*)pantalla(1,0,0,0); int x,k,F=W->ef*56,G=F-56; if(!b||G>=440){ W->ef=0; saca(0,320); return; }
  for(x=0;x<320;x++){ int q=2*(F-x),r=2*(G-x),e; if(q<=-44) break; if(r<0) r=0; u16*d=b+x*240+239; const u16*o=COL(x)+239; e=q>240?240:q; for(k=r;k<e;k++) d[-k]=o[-k];
    e=q+44>240?240:q+44; for(k=q<0?0:q;k<e;k++) d[-k]= k<q+8?BL: k<q+32?RJ: NG; }
  W->ef++; vacia(b,0x25800);
}
static NI void bip(int n){ suena(0,0,0,n); }

// ------------------------------------------------------------ archivos
static NI int trae_lam(int i){ if(W->en_lam==i) return 1; W->en_lam=-1; if(salta(W->h,W->olam+i*(512+LP),0)||lee(W->lam,1,512+LP,W->h)!=512+LP) return 0; W->en_lam=i; return 1; }
static NI void cabeza(void){
  int x,k,i=(TAB==0?0:TAB==2?3:W->cat>=0?2:1)+(EST[19]>0&&EST[4]>0&&EST[4]<=160?4:0);
  if(W->en_cab!=i){ W->en_cab=-1; if(salta(W->h,W->ocab+i*(512+320*32),0)||lee(W->cab,1,512+320*32,W->h)!=512+320*32) return; W->en_cab=i; }
  const u16*p=(const u16*)W->cab; const u8*l=W->cab+512; for(x=0;x<320;x++,l+=32){ u16*d=COL(x)+LH; for(k=0;k<32;k++) d[k]=p[l[k]]; }
}
static NI void carga(void){
  u32 c[8]; W->listo=-1; W->en_lam=W->en_cab=W->ult=W->de=W->vin=W->ley=W->cat=-1; W->hm=-1;
  W->h=abre(DIR "abajo.bin",RB); if(!W->h||lee(c,1,32,W->h)!=32||c[0]!=0x42413450) return;
  W->olam=c[2]; W->ocab=c[3]; W->ovid=c[6]; W->fijo=pide(c[1]); W->lam=pide(512+LP); W->cab=pide(512+320*32); if(!W->fijo||!W->lam||!W->cab) return;
  if(lee(W->fijo,1,c[1],W->h)!=c[1]) return;
  W->listo=1;
}
static NI void guarda_aj(void){ void*h; W->aj[0]=I(0x939054)!=0; W->aj[1]=I(0x93cb34)!=0; W->aj[2]=I(0x93fb60)!=0; h=abre(AJS,WB); if(h){ graba(W->aj,1,4,h); cierra(h); } }
// al arrancar, antes de crear la imagen: L apretado o ajuste en NO = sin suavizado. devuelve el ancho de la imagen
U int suave(void){ void*h; int v=1; W->aj[0]=1; W->aj[3]=1; h=abre(AJS,RB); if(h){ u8 a[4]; if(lee(a,1,4,h)==4){ int i; for(i=0;i<4;i++) W->aj[i]=a[i]&1; W->ajok=1; } cierra(h); } v=W->aj[3]; hid(); if(teclas()&0x200) v=0; SUAVE=v; return 240<<v; }

// ------------------------------------------------------------ HOY
static NI void hoy(void){
  char b[32]; int i,m=0,d=EST[1],s,ll=-1,x,n=0; s8 r[22]; const char*t;
  if(d<0) d=0; for(;d>=MES[m];m=m==11?0:m+1) d-=MES[m];
  s=EST[1]+5; s%=7; if(s<0) s=0;
  sprintf_(b,T_D,d+1); x=texto(NU,6,83,BL,b,0)+8;
  texto(GD,x+2,55,BL,nth(DIA,s),0); texto(MI,x+1,70,AM,nth(MESN,m),0); if((u32)EST[2]<6) texto(MI,x-1,85,C5(255,120,90),nth(MOM,EST[2]),0);
  sprintf_(b,"\302\245 %d",EST[3]); i=0; while(b[i]) i++; if(i>6){ int k; for(k=i;k>=i-3;k--) b[k+1]=b[k]; b[i-3]=' '; if(i>9){ for(k=i+1;k>=i-6;k--) b[k+1]=b[k]; b[i-6]=' '; } } texto(ME,314,52,AM,b,2);
  for(i=0;i<7;i++){
    int q=EST[1]+i,cx=i?30+(i*89>>1):27,y=i?98-(i*7)/5:95; u32 p= q<366? pronos(q,EST[1]):0; int a=p&15,e=p>>4&15,z=i?S_CLN:S_CLB,zm=i?S_MCN:S_MCB; if(a>4) a=0; if(e>4) e=a;
    if(a==1&&ll<0) ll=i;
    if(a==e) spr(z+a,cx-17,y+15-!i); else { spr(zm+a,cx-(i?20:21),y+16+!i*2); spr(zm+e,cx-1,y+24+!i*2); }
    t=nth(DI3,s); if(i) texto(CH,cx+1,y+11,s==0?C5(255,120,110):BL,t,1); else texto(ME,cx+1,y+13,BL,t,1);
    sprintf_(b,T_D,d+1); if(i) texto(CH,cx-1,y+46,AM,b,1); else texto(ME,cx-3,y+49,NG,b,1);
    if(++s==7) s=0; if(++d==MES[m]){ d=0; m=m==11?0:m+1; }
  }
  if(ll<0) t="Semana sin lluvia"; else if(!ll) t="Hoy llueve"; else if(ll==1) t="Ma\303\261ana llueve"; else { sprintf_(b,"Lluvia en %d d\303\255as",ll); t=b; }
  texto(CH,314,77,NG,t,2);
  for(i=0;i<22;i++) r[i]=-1;
  for(i=0;i<21;i++){ int id=*(u16*)(0x797414+i*16),k=*(u16*)(0x797416+i*16),a; if(!id) continue; a=arcano(id)-1; if((u32)a<21&&r[a]<0){ r[a]=k>10?10:k; n++; } }
  if(W->vin<0) for(i=0;i<21;i++) if(r[i]>=0){ W->vin=i; break; }
  for(i=0;i<21;i++){
    x=2+i%11*29; int y=i<11?169:205; if(i==W->vin) rect(x-2,y-2,31,37,AM); spr(S_CARTA+(r[i]>=0?i+1:0),x,y); if(r[i]<0) continue;
    if(r[i]<10){ b[0]=48+r[i]; b[1]=0; texto(HU,x+13,y+28,NG,b,1); texto(ME,x+13,y+28,BL,b,1); }
    else { int k; for(k=0;k<9;k++) texto(CH,x+13+k%3-1,y+26+k/3-1,NG,"MAX",1); texto(CH,x+13,y+26,AM,"MAX",1); }
  }
  sprintf_(b,T_D,n); texto(ME,306,219,AM,b,1); texto(CH,306,233,GC,"de 21",1);
  i=W->vin; if(i<0){ texto(CH,8,161,BL,"A\303\272n no tienes v\303\255nculos. Habla con la gente.",0); return; }
  x=texto(ME,8,162,AM,nth(ARC,i),0); texto(CH,x+8,161,r[i]>=0?BL:GC,r[i]>=0?nth(QUI,i):"A\303\272n sin descubrir",0);
  for(d=0;d<10;d++) spr(S_PIP+(d<r[i]?r[i]>=10?2:1:0),224+d*9,147-(d*9>>5));
}
// ------------------------------------------------------------ MAPA
static NI int partes(u32 a,u32 b){ int q=0,i; u32 r=0; if(!b) return 0; for(i=31;i>=0;i--){ r=r<<1|(a>>i&1); q<<=1; if(r>=b){ r-=b; q|=1; } } return q; }   // a/b
#ifdef TODO
#define VIS(c,r) (vis!=0)
#else
#define VIS(c,r) (vis && vis[r]>>(c)&1)
#endif
#define PX(c) (10+(c)*8)
#define PY(r) (39+(r)*8)
#define K_CU C5(255,226,0)
#define K_PA C5(236,232,220)
#define K_PU C5(255,110,0)
#define K_CO C5(40,120,240)
// Exact input snapshot for the map. Reuse the existing framebuffer when nothing
// visible has changed. The cache is optional if the heap is exhausted.
typedef struct {
  u32 cells[1536], visible[12], state[4], chests[24];
  u16 player;
  int has_visible, valid;
} MAPCACHE;
static NI int igual_palabras(const u32*a,const u32*b,int n){
  int i; for(i=0;i<n;i++) if(a[i]!=b[i]) return 0; return 1;
}
static NI int mapa_igual(int entera){
  MAPCACHE*m=(MAPCACHE*)W->mapcache;
  const u32*c=(const u32*)(CAMPO+0x54);
  const u32*v=(const u32*)I(0x764658);
  u32 st[4]={(u32)EST[4],(u32)EST[5],(u32)EST[3],(u32)I(CAMPO+0x44)};
  u32 ch[24]; int i,k,ok;
  if(!m){ m=pide(sizeof(MAPCACHE)); if(!m) return 0; W->mapcache=m; m->valid=0; }
  for(i=0;i<8;i++){
    int a=0x7e80a0+i*0x168;
    ch[3*i]=I(a)!=0;
    ch[3*i+1]=ch[3*i]?(u32)I(a+0x150):0;
    ch[3*i+2]=ch[3*i]?(u32)I(a+0x158):0;
  }
  ok=!entera&&m->valid&&m->has_visible==(v!=0)
     &&igual_palabras(m->state,st,4)&&igual_palabras(m->chests,ch,24)
     &&m->player==*(const u16*)(CAMPO+0x46)
     &&(!v||igual_palabras(m->visible,v,12))
     &&igual_palabras(m->cells,c,1536);
  if(ok) return 1;
  copia(m->cells,c,0x1800); if(v) copia(m->visible,v,48);
  copia(m->state,st,sizeof(st)); copia(m->chests,ch,sizeof(ch));
  m->player=*(const u16*)(CAMPO+0x46); m->has_visible=v!=0; m->valid=1;
  return 0;
}
static NI void mapa(int entera){
  char b[24]; const u16*vis=(const u16*)I(0x764658); int x,y,tot=0,ex=0,i,p=EST[4]-1;
  if(mapa_igual(entera)){ W->parte=2; return; }
  if(!entera) resta(6,142,34,236);
  for(y=0;y<24;y++) for(x=0;x<16;x++){
    u8*c=CEL(x,y); if(c[0]!=1) continue; tot++; if(!VIS(x,y)) continue; ex++;
    int px=PX(x),py=PY(y); u32 k= c[4]>2? K_CU : K_PA; u8 e=c[10], q=c[11];
    rect(px,py,7,7,k);
    int gd= x<15 && c[4]>6 && c[20]==c[4] && c[16]==1 && VIS(x+1,y), gb= y<23 && c[4]>6 && c[0x104]==c[4] && c[0x100]==1 && VIS(x,y+1);
    if(gd) rect(px+7,py,1,gb?8:7,k); else if(e&8){ if((q&8)&&!(q&0x80)) rect(px+6,py+1,3,5,K_PU); else rect(px+7,py+2,1,3,k); }
    if(gb) rect(px,py+7,7,1,k); else if(e&4){ if((q&4)&&!(q&0x40)) rect(px+1,py+6,5,3,K_PU); else rect(px+2,py+7,3,1,k); }
  }
  for(i=0;i<8;i++){ int o=0x7e80a0+i*0x168; if(!I(o)) continue;
    int cx=((int)*(float*)(o+0x150)+600), cz=((int)*(float*)(o+0x158)+600); if(cx<0||cz<0) continue;
    for(x=0;cx>=1200;x++) cx-=1200; for(y=0;cz>=1200;y++) cz-=1200;
    if(x<16&&y<24&&VIS(x,y)){ rect(PX(x),PY(y),7,7,NG); rect(PX(x)+1,PY(y)+1,5,5,K_CO); } }
  x=*(u8*)(CAMPO+0x46); y=*(u8*)(CAMPO+0x47); if(tot&&x<16&&y<24&&VIS(x,y)){ rect(PX(x),PY(y),7,7,NG); rect(PX(x)+1,PY(y)+1,5,5,VE); }
  if(!tot){ texto(GD,74,126,BL,"SIN MAPA",1); texto(CH,74,146,AM,"Se siente una",1); texto(CH,74,160,AM,"presencia muy fuerte...",1); }
  i=EST[5]; if(tot&&i>>16){ x=i&15; y=i>>8&31; rect(PX(x)-2,PY(y)-2,11,11,NG); rect(PX(x)-1,PY(y)-1,9,9,BL); rect(PX(x)+1,PY(y)+1,5,5,RJ); }
  i=partes(ex*100,tot); int hm=p<<8|i; hm=(hm*2+!tot)*31+EST[3]; if(!entera&&hm==W->hm){ W->parte=1; return; }
  W->hm=hm; if(!entera) resta(156,320,32,240);
  int d=0,n=p; while(n>=20){ n-=20; d++; } if(d==0) n-=5; if(d==6&&n>2&&n<9){ n-=2; d=8; }
  texto(GD,170,64,BL,nth(MZ1,d),0); texto(MI,170,84,AM,nth(MZ2,d),0);
  if(n>0){ sprintf_(b,T_D,n); texto(NU,198,149,NG,b,1); } else texto(GD,198,140,NG,"--",1);
  if(tot) sprintf_(b,"%d%%",i); texto(GD,276,136,NG,tot?b:"--",1);
  for(x=0;x<80;x++) rect(236+x,144-(x>>4),1,6,x*5<i*4?RJ:C5(206,200,184));
  texto(CH,172,213,AM,"L / R: mover la c\303\241mara",0);
  sprintf_(b,"\302\245 %d",EST[3]); texto(ME,314,226,AM,b,2);
}
// ------------------------------------------------------------ WIKI
#define TIENE(id) (W->bits[(id)>>5]>>((id)&31)&1)
static NI int vale(int i){ return W->todos||TIENE(W->f[i].id); }
static NI int mueve(int i,int d){ int k; for(k=0;k<W->n;k++){ i+=d; if(i<0) i=W->n-1; if(i>=W->n) i=0; if(vale(i)) return i; } return -1; }
static NI void wcarga(void){
  W->wok=-1; W->wh=abre(DIR "wiki.bin",RB); if(!W->wh) return;
  u32 c[4]; if(lee(c,1,16,W->wh)!=16||c[0]!=0x334b4957||c[1]>255||c[2]>65536||c[3]!=NV) return;
  W->n=c[1]; W->mayor=c[2]; W->f=pide(W->n*sizeof(FICHA)); W->buf=pide(W->mayor); if(!W->f||!W->buf) return;
  if(lineal_libre()>TODO_MAX+(3u<<20)) W->tod=lineal(TODO_MAX);   // la vuelta entera se guarda en memoria: leer la SD en cada vista frenaba el juego
  if(lee(W->f,1,W->n*sizeof(FICHA),W->wh)!=W->n*sizeof(FICHA)) return;
  W->wok=1; W->ley=-1; W->sel=mueve(-1,1);
}
static NI void elige(int i){ W->sel=i; W->cua=0; W->ley=-1; REDIB=1; }
// pinta el cuadro ya leido sobre la lamina, en una pantalla de 240 de alto por columnas; s = columnas que aun no han entrado
static NI void modelo(u8*fb,int s){
  u16 col[MH]; const u16*lp=(const u16*)W->lam; const u8*p=W->p,*e=p+W->mayor; int x,y,k;
  for(x=-s;x<MW;x++){
    if(x>=0){ const u8*l=W->lam+512+x*LH+LH-MH; for(y=0;y<MH;y++) col[y]=lp[l[y]]; }
    // la figura pasa por detras de la hoja blanca (y<=lim) y de las letras del nombre
    int lim=x<=126?-1:x<135?81-(135-x)*80/9:81,nom=x>127?137:MH;
    y=0; while(p<e&&(k=*p++)){ if(k<128) y+=k; else if(x<0) p+=k-127; else for(k-=127;k&&p<e;k--,p++,y++) if(y<MH&&y>lim&&!(y>nom&&col[y]>=0xf79e)) col[y]=W->pal[*p]; }
    if(x>=0){ if(x+s>=MW) p=e; copia(fb+x*480+2*(LH-MH),col,2*MH); }
  }
}
static NI int trozo(u32 n){ // siguiente trozo de la vuelta, seguido y sin buscar posicion
  if(n>W->tt-W->tl) n=W->tt-W->tl; if(n&&lee(W->tod+W->tl,1,n,W->wh)!=n){ W->ley=-1; return 0; } W->tl+=n; return 1; }
static NI int trae(void){ // prepara el cuadro actual de la ficha elegida
  FICHA*f=W->f+W->sel;
  if(W->ley!=W->sel||W->en_lam!=1000+W->sel){ W->en_lam=-1; W->tl=0; W->cua=0; if(salta(W->wh,f->pos,0)||lee(W->lam,1,512+LP,W->wh)!=512+LP||lee(W->pal,1,512,W->wh)!=512||lee(W->of,1,sizeof W->of,W->wh)!=sizeof W->of) return 0; W->ley=W->sel; W->en_lam=1000+W->sel; W->tt=W->of[NV]-W->of[0]; }
  u32 a=W->of[W->cua],b=W->of[W->cua+1]; if(b<a||b-a>W->mayor) return 0;
  if(W->tod&&W->tt<=TODO_MAX){ b-=W->of[0]; if(b>W->tl&&!trozo(b-W->tl)) return 0; W->p=W->tod+a-W->of[0]; return 1; }
  W->p=W->buf; return !salta(W->wh,f->pos+a,0) && lee(W->buf,1,b-a,W->wh)==b-a;
}
static NI void aviso(const char*a,const char*b){ trae_lam(VACIA); resta(0,320,32,240); rect(20,96,280,66,RJ); rect(16,92,280,66,NG); texto(MI,156,122,AM,a,1); texto(CH,156,144,BL,b,1); }
static NI void wiki(void){
  char b[32]; int n,k=0,y=0,id;
  if(!W->wok) wcarga();
  if(W->wok<0){ aviso("FALTA WIKI.BIN","Copia wiki.bin en la carpeta Persona4Port de la SD."); return; }
  if(W->sel<0||!vale(W->sel)){ W->sel=mueve(W->sel<0?-1:W->sel,1); W->cua=0; W->ley=-1; }
  if(W->sel<0){ aviso("A\303\232N NO HAY PERSONAS","Toca aqu\303\255 para verlas todas."); return; }
  if(W->ley!=W->sel) W->ent=W->ef?0:6;
  if(!trae()) return;
  resta(0,320,32,240); if(!W->ent) modelo((u8*)FUERA,0);
  for(n=0;n<W->n;n++){ int v=TIENE(W->f[n].id); y+=v; if(n<=W->sel) k+=W->todos||v; } id=W->f[W->sel].id;
  sprintf_(b,T_DD,k,W->todos?W->n:y); texto(ME,65,234,BL,b,1);
  texto(ME,186,234,NG,W->todos?"VISTAS":"VER TODAS",1); texto(ME,280,234,BL,"ARCANO",1);
  int cx=W->f[W->sel].niv>1||id==1?228:241; // junto a "SEGUNDA FORMA" hay menos sitio
  if(!W->todos){ sprintf_(b,T_D,y); texto(ME,cx,115,NG,b,1); sprintf_(b,"de %d",W->n); texto(CH,cx,127,NG,b,1); }
  else { int v=TIENE(id); u16 c=v?C5(0,130,60):C5(200,20,10); texto(CH,cx,114,c,v?"Ya la":"Sin",1); texto(CH,cx,126,c,v?"viste":"ver",1); }
  W->tick=reloj();
}
static const u8 ALI[7]={1,7,2,6,4,10,17};
static NI int apunta(int id){ if(id<1||id>255||TIENE(id)) return 0; W->bits[id>>5]|=1u<<(id&31); return 1; }
static NI void busca(void){
  int i,j,c=0; void*h;
  if(!W->vista){ W->vista=1; h=abre(WIS,RB); if(h){ u32 t[8]; if(lee(t,1,32,h)==32) for(i=0;i<8;i++) W->bits[i]|=t[i]; cierra(h); } }
  for(i=0;i<12;i++){ u16*p=(u16*)(0x797f8c+i*0x30); if(p[0]&1) c|=apunta(p[1]); }
  for(i=1;i<208;i++){ u16*p=(u16*)(0x7981cc+i*0x30); if((p[0]&1)&&p[1]==i) c|=apunta(i); }
  for(i=0;i<21;i++){ int id=*(u16*)(0x797414+i*16); if(!id) continue; int a=arcano(id)-1;
    for(j=0;j<7;j++) if(ALI[j]==a){ u16*p=(u16*)(0x796ea0+j*0x88); if((p[2]&1)&&p[3]>=192&&p[3]<208) c|=apunta(p[3]); } }
  if(c){ h=abre(WIS,WB); if(h){ graba(W->bits,1,32,h); cierra(h); } if(TAB==1&&W->cat<0) REDIB=1; }
}
// ------------------------------------------------------------ SALTOS (la tele)
#define NC(c) ((int)W->tn[c])
#define LISTA 932352u    // la lista de destinos va al final de abajo.bin (ver preparador/unificado/saltos.py)
static NI void tcarga(void){ // tn, tp: lista propia; las fotos de tele.bin son opcionales y solo se usan si coinciden
  u32 c[15],t[15]; int i; W->tok=-1; if(salta(W->h,LISTA,0)||lee(c,1,60,W->h)!=60||c[0]!=0x56543450||c[1]!=128) return;
  for(i=0;i<6;i++){ W->tn[i]=c[2+i]; W->tp[i]=LISTA+c[8+i]; }
  W->trec=0; W->th=abre(DIR "tele.bin",RB);
  if(W->th){ int va=lee(t,1,60,W->th)==60&&t[0]==0x56543450&&t[1]>640&&t[1]<=40000; for(i=0;va&&i<6;i++) if(t[2+i]!=c[2+i]) va=0; if(va){ W->trec=t[1]; W->tfoto=t[8]; } else { cierra(W->th); W->th=0; } }
  W->foto=pide(W->trec?W->trec:128); if(!W->foto&&W->trec){ cierra(W->th); W->th=0; W->trec=0; W->foto=pide(128); } if(W->foto) W->tok=1;
}
#define VID ((const u16*)(W->fijo+W->ovid))      // x0, columnas, pixeles; luego (abajo,cuantos) por columna
static NI void pinta_tele(int nieve){
  const u16*v=VID,*p=(const u16*)(W->foto+128); const u8*t=(const u8*)(v+4),*o=W->foto+128+512; int i,k; u32 r=W->az|1; u8 raya[208]; static const u16 G[8]={C5(18,18,22),C5(44,44,50),C5(80,80,88),C5(112,112,120),C5(150,150,158),C5(186,186,194),C5(220,220,226),C5(250,250,255)};
  if(nieve) for(i=0;i<208;i++){ r=r*1103515245+12345; raya[i]=(r>>16&3)+((r>>24&15)==0?1:0); }
  for(i=0;i<v[1];i++,t+=2){ u16*d=COL(v[0]+i)+t[0]; int n=t[1];
    if(nieve) for(k=0;k<n;k++){ if(!(k&3)) r=r*1103515245+12345; int q=(r>>(16+(k&3)*3)&3)+raya[t[0]+k]; d[k]=G[q>7?7:q]; }
    else if(!W->trec) for(k=0;k<n;k++) d[k]=(k+i)%12<2?C5(34,31,26):C5(22,20,17);
    else { for(k=0;k<n;k++) d[k]=p[o[k]]; o+=n; } }
  W->az=r;
}
static NI void letrero(void){ // nombre del destino, contador y aguja
  char b[24]; int c=W->cat,n=NC(c),x; const DEST*D=(const DEST*)W->foto; resta(104,320,150,197); resta(104,302,195,218); resta(0,90,218,240);
  if(W->tok>0&&W->de==(c<<16|W->pos[c])){ texto(D->f,113,D->f==GD?176:174,BL,D->t1,0); texto(CH,112,189,AM,D->t2,0); }
  x=130+(n>1?partes(W->pos[c]*164,n-1):0); rect(x-2,197,6,20,NG); rect(x-1,196,4,20,RJ); rect(x-3,195,8,4,RJ); rect(x-2,199,6,2,RJ);
  sprintf_(b,T_DD,W->pos[c]+1,n); texto(ME,46,235,BL,b,1);
}
static NI void saltos(void){
  if(!W->tok) tcarga(); if(W->tok<0){ aviso("ABAJO.BIN ES VIEJO","Vuelve a usar el instalador nuevo del port."); return; }
  if(!trae_lam(SAL+W->cat)) return; resta(0,320,32,240); if(W->de!=(W->cat<<16|W->pos[W->cat])) W->nieve=6; pinta_tele(W->nieve>0||W->yendo); letrero();
}
static NI void sintoniza(int p){ int c=W->cat,n=NC(c); if(n<1) return; if(p<0) p=n-1; if(p>=n) p=0; if(p==W->pos[c]) return; W->pos[c]=p; W->nieve=6; letrero(); saca(0,320); }
// un salto cambia de verdad la historia y no hay vuelta atras dentro del juego: se avisa y se pide un segundo toque
static NI void avisa(void){
  rect(104,38,210,152,AM); rect(106,40,206,148,NG); texto(ME,209,62,AM,"\302\241CUIDADO!",1);
  texto(CH,209,82,BL,"Saltar cambia la historia:",1); texto(CH,209,97,BL,"puedes perderte partes del juego.",1);
  texto(CH,209,117,BL,"Guarda antes en otra ranura. Para",1); texto(CH,209,132,BL,"volver, carga esa partida.",1);
  texto(CH,209,155,AM,"Toca otra vez el bot\303\263n: saltar",1); texto(CH,209,172,GC,"Toca otro sitio: cancelar",1); saca(0,320);
}
static NI int trae_dest(void){ int c=W->cat,p=W->pos[c]; W->nieve=0; if(W->de==(c<<16|p)) return 1; W->de=-1; if(salta(W->h,W->tp[c]+p*128,0)||lee(W->foto,1,128,W->h)!=128) return 0;
  if(W->trec){ int i,k=p; for(i=0;i<c;i++) k+=NC(i); if(salta(W->th,W->tfoto+k*W->trec+128,0)||lee(W->foto+128,1,W->trec-128,W->th)!=W->trec-128) return 0; }
  W->de=c<<16|p; return 1; }
static NI void tpaso(void){ // cada cuadro en la pagina de los saltos
  u16 t[4]; int c=W->cat; if(W->tok<=0||W->av) return; toque(t);
  if(!(t[0]|t[1])) W->mant=0;
  else if(W->mant==3){ int x=t[0]-130; x=x<0?0:x>164?164:x; sintoniza(x*(NC(c)-1)/164); }
  else if(W->mant){ int k=++W->cuenta; if(k>14&&k%3==0) sintoniza(W->pos[c]+(W->mant==1?-1:1)*(k>150?10:k>70?3:1)); }
  if(W->yendo){ if(++W->yendo>24&&SALTO[0]==-1){ W->yendo=0; W->nieve=1; } else { if(W->yendo&1){ pinta_tele(1); saca(104,288); } return; } }
  if(!W->nieve) return;
  if(--W->nieve){ pinta_tele(1); saca(104,288); return; }
  if(W->mant==3){ W->nieve=2; return; }
  if(!trae_dest()) return;
  pinta_tele(0); letrero(); saca(0,320);
}
// ------------------------------------------------------------ AJUSTES
static const int DIRA[3]={0x939054,0x93cb34,0x93fb60};
static NI void ajustes(int entera){
  char b[32]; int i,v; if(!entera) resta(0,320,216,240);
  for(i=0;i<4;i++){ v=i<3?I(DIRA[i])!=0:W->aj[3]; spr(S_INT+v,238,40+i*45); }
  i=PASOS; sprintf_(b,"%d cuadros por segundo",i<0?0:i>99?99:i); texto(CH,8,235,BL,b,0); texto(CH,314,233,AM,"Toca una fila para cambiarla",2);
}
// ------------------------------------------------------------ lo que llama el juego
static int conmapa(int p){ if(p<6||p>153) return 0; while(p>=20) p-=20; return p>0; } // las entradas de cada mazmorra no tienen mapa
static NI int pagina(void){ if(TAB==2) return AJU; if(TAB==1) return W->cat>=0?SAL+W->cat:WIKI; if(EST[19]<=0) return TIT; return conmapa(EST[4]-1)?MAPA:HOY; }
static int grupo(int p){ return p>=SAL&&p<WIKI?SAL:p; }
static NI void firma(void){ // portada: bandera de Colombia y quien lo hizo
  rect(8,39,38,26,NG); rect(9,40,36,12,C5(252,209,22)); rect(9,52,36,6,C5(0,56,147)); rect(9,58,36,6,C5(206,17,38));
  texto(ME,53,57,NG,"Hecho con Claude",0);
}
U int bdibuja(void){ // 1 = pagina dibujada; 0 = faltan los archivos, que dibuje el juego como antes
  if(!W->listo) carga(); if(W->listo<0) return 0;
  if(!FUERA){ FUERA=pide(0x25800); if(!FUERA) return 0; }
  REDIB=0; int p=pagina(),misma=p==W->ult&&!W->ef; W->parte=0;
  if(!misma&&W->ult>=0&&grupo(p)!=grupo(W->ult)&&!W->ef) W->ef=1;
  if(p<WIKI&&p>=0&&(p<SAL)&&!trae_lam(p)) return 0;
  if(!misma) cabeza();
  if(p<SAL&&!(misma&&(p==MAPA||p==AJU))) resta(0,320,32,240);
  if(p==HOY) hoy(); else if(p==MAPA) mapa(!misma); else if(p==AJU) ajustes(!misma); else if(p==TIT) firma(); else if(p==WIKI) wiki(); else if(p>=SAL) saltos();
  W->ult=p; if(!W->ef&&W->parte!=2){ if(W->parte) saca(6,142); else saca(0,320); }
  return 1;
}
static const s16 TX[5]={0,62,136,224,320};
U int btoca(int x,int y){ // toque nuevo; 1 = atendido
  int i,p; if(W->listo<=0) return 0; if(TOCANDO) return 1; p=pagina();
  if(y<32){ W->av=0; for(i=0;i<3&&x>=TX[i+1];i++);
    int t=i==0?0:i==3?2:1; if(i==2&&W->cat<0) W->cat=W->ucat; if(i!=2&&W->cat>=0){ W->ucat=W->cat; W->cat=-1; }   // 0 HOY o MAPA, 1 WIKI o SALTOS, 2 AJUSTES
    TAB=t; if(pagina()!=p){ REDIB=1; bip(0); W->mant=0; } return 1; }
  if(p==HOY&&y>=166){ i=(y>=204?11:0)+(x-2)/29; if(x>=2&&i<21&&i!=W->vin){ W->vin=i; REDIB=1; bip(0); } return 1; }
  if(p==AJU){ i=(y-34)/45; if(y>=34&&i<4){ if(i<3) I(DIRA[i])=!I(DIRA[i]); else W->aj[3]=!W->aj[3]; guarda_aj(); REDIB=1; bip(1); } return 1; }
  if(p==WIKI){ if(W->wok<=0) return 1;
    if(W->sel<0){ W->todos=1; REDIB=1; bip(1); return 1; }
    if(y>=212&&x>=242){ int a=W->f[W->sel].arc,k; i=W->sel; for(k=0;k<W->n;k++){ i=mueve(i,1); if(i<0||W->f[i].arc!=a) break; } if(i>=0&&i!=W->sel) elige(i); bip(0); return 1; }
    if(y>=212&&x>=134){ W->todos=!W->todos; elige(W->sel); bip(1); return 1; }
    if(x<150){ i=mueve(W->sel,x<65?-1:1); if(i>=0) elige(i); bip(0); }
    return 1; }
  if(p>=SAL&&p<WIKI){ int c=W->cat; W->cuenta=0; if(W->tok<=0||W->yendo) return 1;
    if(W->av&&!(y>=216&&x>=192)){ W->av=0; W->nieve=4; REDIB=1; bip(0); return 1; }
    if(y>=216){ if(x>=192){ if(!trae_dest()) return 1; if(!W->av){ W->av=1; W->nieve=0; avisa(); bip(0); return 1; } W->av=0; REDIB=1; SALTO[2]=0; SALTO[1]=((DEST*)W->foto)->val; SALTO[0]=c; W->suelta=SUELTA; W->yendo=1; bip(1); } else if(x>=94){ W->az=W->az*1103515245+12345+CUADRO; sintoniza((W->az>>16)*NC(c)>>16); bip(0); } return 1; }
    if(y>=192&&x>=102){ if(x<126){ W->mant=1; sintoniza(W->pos[c]-1); } else if(x>=298){ W->mant=2; sintoniza(W->pos[c]+1); } else { W->mant=3; } bip(0); return 1; }
    if(x<104){ i=(y-36)*10/296; if(i<0) i=0; if(i<6&&i!=c&&NC(i)>0){ W->cat=i; W->nieve=6; REDIB=1; bip(0); } }
    return 1; }
  return 1;
}
// ---- al saltar, el juego solo cierra lo suyo: lo que quede vivo del sitio anterior (tiendas, menus, ventanas) se elimina aqui
typedef struct TA{ char n[24]; u32 h,fl,x[5]; void*fin,*dat; struct TA*sig; } TA;
extern void olvidapisos(void); extern TA*hay(const char*); extern int mata(TA*); extern void cierraven(int),borrara(int);
#define VIVA(t) ((t)&&(((t)->fl&15)-1u)<2)
static NI void matatodas(const char*n,int k){ TA*t; while(k--){ t=hay(n); if(!VIVA(t)) return; mata(t); } }
// el piso que se abandona guarda su mapa DESPUES de limpia(): se borra otra vez justo antes de cargar el siguiente
U void pisosal(void){ if(W->op){ W->op=0; olvidapisos(); } }
U void limpia(void){ // se llama justo antes de cambiar de sitio
  I(0x7642e4)=0;                                   // la escena se vuelve a dibujar aunque el salto corte una carga (si no, el combate se atasca)
  W->op=1; olvidapisos();                                   // mapas de piso ya generados: van por numero de piso, sin decir de que mazmorra. Reusarlos en otra pedia habitaciones que no tiene (cuelgue)
  static const u32 L[2]={0x764adc,0x764af4}; TA*t; int k,l;
  matatodas("evtEvent",8);                         // escena en marcha: dialogos, retratos, modelos
  for(k=0;k<24;k++){                               // guiones del mapa que siguieran corriendo (retienen 170 KB)
    t=0; for(l=0;l<2&&!t;l++) for(t=(TA*)I(L[l]);t&&!((u32)t->fin==0x3003f4&&VIVA(t));t=t->sig);
    if(!t) break; mata(t);
  }
  matatodas("cutinDrawProc",8);                    // retrato redondo del guia (Teddie/Rise)
  borrara(0); borrara(1);                          // retratos grandes que se quedaban pegados en el sitio nuevo
  W->tienda=hay("Y_FclShopMainProc")||hay("46ShopSystem")?2:hay("Y_FclCombineProc")?1:0;
  if(hay("battle")){ W->vf=0; W->vc=1; for(k=9;k<64;k++) if(I(0x8817e0+32*k+0x28)) W->vm[k>>5]|=1u<<(k&31); }   // avisos de esta pelea
}
// ventanas de texto de una pelea cortada por un salto ("Sentiste un aumento..."): se cierran solo cuando esa pelea ya no existe (antes la rompia)
static NI void avisos(void){
  int k; if(!W->vf){ if(!hay("battle")) W->vf=1; else if(++W->vc>1200) W->vc=W->vm[0]=W->vm[1]=0; return; }
  if(++W->vf<300) return;                          // el guia (Teddie/Rise) cierra el suyo por su cuenta: solo quedan las huerfanas
  for(k=9;k<64;k++) if(W->vm[k>>5]>>(k&31)&1) cierraven(k);
  W->vc=W->vm[0]=W->vm[1]=0;
}
static NI void limpia2(void){ // un cuadro despues, cuando el juego ya cerro lo suyo: dibujos sueltos y ventanas de texto de las tiendas
  int k; if(W->tienda==2){ matatodas("Y_FclShopDrawMainProc",4); matatodas("WeaponShopSprProc",600); matatodas("YazyDrawBox",40); matatodas("ListProc",40); }
  for(k=9;k<64;k++) cierraven(k);
  W->tienda=0;
}
#ifdef TRAZA
static NI void quedan(void){
  static const u32 L[3]={0x764adc,0x764af4,0x764ae8}; int l; for(l=0;l<3;l++){ TA*t=(TA*)I(L[l]),*a=0; int k=0; for(;t;t=t->sig){ if(a&&a->h==t->h&&a->fin==t->fin){ k++; continue; } if(a) registra("QUEDA %d %s x%d %x\n",l,a->n,k,(u32)a->fin); a=t; k=1; } if(a) registra("QUEDA %d %s x%d %x\n",l,a->n,k,(u32)a->fin); }
}
#endif
// una escena suelta que termina no dice a donde seguir: el juego quedaba en negro y no aceptaba mas saltos. Se vuelve a la casa, como hacen los videos
// Solo si se llego con un salto: en la historia el juego tambien pasa ratos sin secuencia (el video de la tele del 14 de abril) y volver a casa se comia las escenas siguientes
static NI void vuelve(void){
  if(SALTO[0]>=0) W->suelta=SUELTA;
  if(!W->suelta||hay("sdlScheduler")){ W->nada=0; return; }
  u32*t=(u32*)I(0x764298); int*g=t?(int*)t[14]:0;      // gestor de secuencias: [0]cambio pedido [1]actual
  if(!g||g[1]>=0||(g[0]&1)||I(0x940ccc)||CUADRO<300){ W->nada=0; return; }
  if(++W->nada<45) return; W->nada=0;
  I(0x940ccc)=-1; if(SALTO[0]<0){ SALTO[2]=0; SALTO[1]=7; SALTO[0]=1; }
}
// de una pelea a una tienda o al Velvet Room: el cierre de la pelea se llevaba las ventanas de texto y el sitio se cerraba solo. Se pasa antes por la casa
static NI void trasborda(void){
  u32*t=(u32*)I(0x764298); int*g=t?(int*)t[14]:0; if(!g) return;
  if(SALTO[0]>=0){ if(SALTO[0]==4&&SALTO[1]<3&&g[1]==6){ W->luego=SALTO[1]+1; W->quieto=0; SALTO[1]=7; SALTO[0]=1; } else if(SALTO[0]!=1||SALTO[1]!=7) W->luego=0; return; }
  if(!W->luego) return;
  if(g[1]!=9||(g[0]&1)){ W->quieto=0; return; }
  if(++W->quieto<60) return;
  SALTO[2]=0; SALTO[1]=W->luego-1; SALTO[0]=4; W->luego=0;
}
// un encuentro de mazmorra cuelga del propio piso ("field event"): si se saltaba en pleno encuentro, la pelea seguia viva encima del sitio nuevo y pisaba memoria (cuelgue).
// el salto se guarda, se cierra la pelea con su final normal y se salta cuando el piso queda libre. fases: 1..4 golpe o contacto, 5..10 empieza la pelea, 11 pelea, 12..18 vuelta al piso
static NI void encuentro(void){
  TA*t; int*q,b,f; u32*s=(u32*)I(0x764298); int*g=s?(int*)s[14]:0;
  f=I(0x762ea0); f=f&&I(f+0x94)!=999;              // el sitio aun se esta cargando (999 = listo): un segundo salto encima mezclaba las habitaciones de dos pisos
  if(SALTO[0]>=0&&f&&W->et<=0){ W->ec=SALTO[0]+1; W->ev=SALTO[1]; W->et=1; W->em=0; SALTO[0]=-1; return; }
  if(W->et>0&&f&&W->et<900){ if(SALTO[0]>=0){ W->ec=SALTO[0]+1; W->ev=SALTO[1]; SALTO[0]=-1; } W->et++; return; }
  if(SALTO[0]>=0&&W->et<=0){ t=hay("field event"); q=t?(int*)t->dat:0; if(!g||g[1]==6||!q||!VIVA(t)||!q[0]) return; W->ec=SALTO[0]+1; W->ev=SALTO[1]; W->et=1; W->em=0; SALTO[0]=-1; }
  if(W->et<=0) return;
  if(SALTO[0]>=0){ W->ec=SALTO[0]+1; W->ev=SALTO[1]; SALTO[0]=-1; }
  W->et++; t=hay("field event"); q=t?(int*)t->dat:0; b=I(0x76449c); f=q&&VIVA(t)&&q[0]?q[1]:0;
  if(b&&!W->em){ t=(TA*)I(b+0xdc8); if(VIVA(t)&&W->et>20){ mata(t); W->em=1; } }
  if(b||(f>=5&&f<100)?W->et<1200:f&&W->et<90) return;
  W->et=0; SALTO[2]=0; SALTO[1]=W->ev; SALTO[0]=W->ec-1;
}
static NI void paso(void);
extern int registra(const char*,...);
U void bpaso(void){ // cada vuelta del juego; mide lo que cuesta la pantalla de abajo y lo deja en el registro
  u32 a=reloj(),v=a-W->m0; W->m0=a; if(v<40000000) W->lento+=((int)v-W->lento)/16;   // media de lo que tarda una vuelta (268 = 1 us)
  paso();
#ifdef PERF_LOG
  a=reloj()-a; W->ms+=a>>8; if(a>W->mx) W->mx=a; if(++W->mn==512){ registra("ABAJO pag %d media %d us max %d us vuelta %d us\n",pagina(),(int)(W->ms>>9),(int)(W->mx>>8),W->lento>>8); W->mn=0; W->ms=W->mx=0; }
#endif
}
static NI void paso(void){
  encuentro(); vuelve(); trasborda();
#ifdef TRAZA
  if(SALTO[0]<0&&W->sal0>=0) quedan();
#endif
  W->sal0=SALTO[0];
  if(W->tienda) limpia2();
  if(W->vc) avisos();
  int c=CUADRO; if(W->ajok==1&&c>2){ int i; for(i=0;i<3;i++) I(DIRA[i])=W->aj[i]; W->ajok=2; }
  if((c&63)==9&&c>300) busca();
  if(W->listo<=0||REDIB) return;
  if(W->ef){ barrido(); return; }
  int p=pagina();
  if(p>=SAL&&p<WIKI){ tpaso(); return; }
  if(p!=WIKI||W->wok<=0||W->sel<0) return;
  static const u8 E[6]={0,4,14,36,72,112};
  int mem=W->tod&&W->tt<=TODO_MAX;
  if(W->ley!=W->sel) return;
  if(mem&&W->tl<W->tt&&!trozo(16384)) return;       // lo que falta entra poco a poco mientras ya gira
  if(W->ent) W->ent--; else { // hasta 15 vistas por segundo de reloj (una vuelta en 4,8 s); si el juego va justo, la mitad de dibujos a la misma velocidad de giro
    u32 t=reloj(),d=t-W->tick,n=0,q=!mem?3:W->lento>9800000?2:1; if(d<q*VISTA-VISTA/8) return;
    while(d>=VISTA-VISTA/8&&n<6){ n++; d=d>VISTA?d-VISTA:0; } W->tick=n<6?t-d:t; u32 c2=W->cua+n; while(c2>=NV) c2-=NV;
    if(mem&&W->of[c2+1]-W->of[0]>W->tl) return; W->cua=c2; }
  if(!trae()) return;
  u8*fb=pantalla(1,0,0,0); if(!fb) return; modelo(fb,E[W->ent]); vacia(fb,MW*480);
}
