// Pantalla de abajo nueva: laberinto = mapa explorado; fuera = clima de 7 dias + vinculos
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned u32; typedef signed char s8;
extern void texto(int x,int y,int f,u32 c,const char*s);
extern int ancho(int f,const char*s);
extern void caja(int x,int y,int w,int h,int r,u32 c);
extern int sprintf_(char*,const char*,...);
extern int memcmp_(const void*,const void*,u32);
extern u32 pronos(int dia,int hoy);
extern int arcano(int id);
#define A __attribute__((section(".a")))
#define Bs __attribute__((section(".b")))
#define Cs __attribute__((section(".c")))
#define D(x) __attribute__((section(x),aligned(1)))
#define I(a) (*(volatile int*)(a))
#define EST ((int*)0x940cd4)     // [0]secuencia [1]dia [2]momento [3]dinero [4..13] antes vida/SP [19]id
#define ANT ((int*)0x940d38)
#define CAMPO 0x7d2510
#define CEL(x,y) ((u8*)(CAMPO+0x54+(((y)*16+(x))<<4)))
#define BL 0xffff
#define AM 0xfee0
#define NG 0x1081
#define GR 0x4206
#define GC 0x9cd3
#define CI 0x5e5f
#define VE 0x878b
#define RJ 0xe1a6
static const char T_CL[] D(".c.r")="Clima de la semana", T_VI[] D(".c.r")="V\303\255nculos", T_NO[] D(".c.r")="A\303\272n no tienes v\303\255nculos.\0Habla con la gente del pueblo.",
 T_LL0[] D(".c.r")="Hoy llueve", T_LL1[] D(".c.r")="Ma\303\261ana llueve", T_LLN[] D(".c.r")="Lluvia en %d d\303\255as", T_LLX[] D(".c.r")="Sin lluvia", T_D[] D(".c.r")="%d";
static const char T_PI[] D(".c.r")="Piso %d", T_EX[] D(".c.r")="Explorado %d%%", T_ES[] D(".c.r")="Escaleras", T_CO[] D(".c.r")="Cofre", T_PU[] D(".c.r")="Puerta", T_TU[] D(".c.r")="T\303\272";
static const char T_MZ[] D(".c.r")="Castillo Yukiko\0Ba\303\261o de vapor\0Marukyu\0Void Quest\0Laboratorio\0Cielo\0Magatsu Inaba\0Yomotsu Hirasaka";

__attribute__((used)) const char T_AR[] D(".a.r")="Loco\0Mago\0Sacerdotisa\0Emperatriz\0Emperador\0Hierofante\0Amantes\0Carro\0Justicia\0Ermita\303\261o\0Fortuna\0Fuerza\0Colgado\0Muerte\0Templanza\0Diablo\0Torre\0Estrella\0Luna\0Sol\0Juicio\0Mundo";
static const u8 MES[] D(".c.r")={30,31,30,31,31,30,31,30,31,31,28,31};

__attribute__((noinline,used)) A const char* lista(const char*s,int n){ while(n-->0){ while(*s++); } return s; }
// piso del laberinto automatico; -1 si no estamos en uno
A static int piso(void){ int t=I(0x764334); if(!t) return -1; t=I(t+0x38); return t? I(t+4) : -1; }

// se llama en lugar de memcmp al refrescar: cambia vida/SP por lo que ahora se muestra
A __attribute__((used)) int prepara(int*n,const int*v,u32 z){
  if(n==EST && n[19]>0){
    int i,p=piso(); u32 h=0; for(i=4;i<14;i++) n[i]=0;
    n[4]=p+1;
    if(p>=0 && p<160){
      const u16*vis=(const u16*)I(0x764658); int pos= v[4]==p+1? v[5]:0, u;
      #define PT(x) ((u32)(x)>>27==1)
      if(n[0]==0xb && I(0x7ef9f8) && PT(u=I(0x7efa04)) && PT(u=I(u+0x220)) && PT(u=I(u+0x38))) pos=0x10000|(I(u+0x44)&31)<<8|(I(u+0x40)&15);
      n[5]=pos;
      if(vis) for(i=0;i<24;i++) h=(h<<5|h>>27)^vis[i]^(vis[i]<<13);
      for(i=0;i<384;i++) h=(h<<1|h>>31)+((u8*)(CAMPO+0x5f))[i*16];
      for(i=0;i<8;i++) h=(h<<1|h>>31)^(I(0x7e80a0+i*0x168)!=0);
    } else for(i=0;i<21;i++) h=(h<<3|h>>29)^*(u32*)(0x797414+i*16);
    n[6]=h;
  }
  return memcmp_(n,v,z);
}

__attribute__((noinline)) Cs static void icono(int x,int y,int t){ // 24x18
  int i;
  if(t==0){ caja(x+8,y,8,18,0,0xfd20); caja(x+5,y+2,14,14,0,0xfd20); caja(x+3,y+5,18,8,0,0xfd20); caja(x+8,y+3,8,12,0,AM); caja(x+6,y+5,12,8,0,AM); return; }
  if(t==4){ for(i=0;i<4;i++) caja(x+(i&1)*3,y+1+i*5,21,3,1,0xc638); return; }
  u32 c= t==2?0xdefb:0x9d15;
  caja(x+2,y+6,20,5,0,c); caja(x+4,y+4,16,8,0,c); caja(x+8,y,8,5,0,c); caja(x+6,y+2,12,4,0,c);
  if(t==1) for(i=0;i<3;i++) caja(x+5+i*6,y+13,2,5,1,CI);
  if(t==3) for(i=0;i<3;i++) caja(x+4+i*6,y+14,3,3,0,BL);
}
A static int cen(int x,int w,int f,const char*s){ return x+((w-ancho(f,s))>>1); }

__attribute__((noinline)) A static void clima(int hoy,char*b){
  int i,m=0,d=hoy,ll=-1; while(d>=MES[m]){ d-=MES[m]; m=m==11?0:m+1; }
  caja(8,72,304,68,8,NG); texto(16,75,0,AM,T_CL);
  int s=hoy+5; while(s>=7) s-=7;
  for(i=0;i<7;i++){
    int x=13+i*42, q=hoy+i; u32 p= q<366? pronos(q,hoy):0; int t=p&15, n=p>>4&15;
    if(t==1&&ll<0) ll=i;
    caja(x,89,40,47,0,i?0x2945:0x6b00);
    const char*w=((const char**)0x4b0498)[s];
    texto(cen(x,40,0,w),89,0,s==0?0xfb6d:BL,w);
    sprintf_(b,T_D,d+1); texto(cen(x,40,0,b),123,0,AM,b);
    if(n==t) icono(x+8,104,t); else { icono(x-1,102,t); icono(x+16,106,n); }
    if(++s==7) s=0; if(++d==MES[m]){ d=0; m=m==11?0:m+1; }
  }
  const char*r=b; if(ll<0) r=T_LLX; else if(ll==0) r=T_LL0; else if(ll==1) r=T_LL1; else sprintf_(b,T_LLN,ll);
  texto(304-ancho(0,r),75,0,CI,r);
}
__attribute__((noinline)) A static void vinculos(void){
  char b[8]; int i,j,n=0,c=0,f=0; caja(8,143,304,94,8,NG);
  for(i=0;i<21;i++) if(*(u16*)(0x797414+i*16)) n++;
  int W=n>12?98:n>6?147:294, R=n>12?7:6, y0=n>12?146:159, pw=n>12?0:n>6?5:18;
  if(n<=12) texto(16,145,0,AM,T_VI);
  if(!n){ texto(16,173,0,BL,T_NO); texto(16,189,0,BL,lista(T_NO,1)); }
  for(i=0;i<21;i++){
    u8*e=(u8*)(0x797410+i*16); int id=*(u16*)(e+4), r=*(u16*)(e+6); if(!id) continue;
    int a=arcano(id)-1; if((u32)a>21) continue; if(r>10) r=10;
    int x=14+c*W,y=y0+f*13; u32 k= e[0]&3?RJ: r==10?AM:VE;
    texto(x,y,0,BL,lista(T_AR,a));
    if(pw) for(j=0;j<10;j++) caja(x+72+j*pw,y+4,pw-1,6,pw>9?2:0,j<r?k:GR);
    sprintf_(b,T_D,r); texto(x+W-10-ancho(0,b),y,0,k,b);
    if(++f==R){ f=0; c++; }
  }
}
__attribute__((noinline)) Cs static void leyenda(void){ int i;
  caja(160,162,152,75,8,NG);
  static const struct{const char*t;u16 c;} L[4] D(".c.r1")={{T_TU,RJ},{T_ES,VE},{T_CO,0xfc00},{T_PU,AM}};
  for(i=0;i<4;i++){ caja(174,170+i*16,8,8,0,L[i].c); texto(190,167+i*16,0,BL,L[i].t); }
}
__attribute__((noinline)) Bs static void laberinto(int p,char*b){
  const u16*vis=(const u16*)I(0x764658); int x,y,tot=0,ex=0,i;
  caja(8,38,146,199,8,NG);
  #define PX(c) (17+(c)*8)
  #define PY(r) (42+(r)*8)
  #ifdef TODO
  #define VIS(c,r) (vis!=0)
  #else
  #define VIS(c,r) (vis && vis[r]>>(c)&1)
  #endif
  for(y=0;y<24;y++) for(x=0;x<16;x++){
    u8*c=CEL(x,y); if(c[0]!=1) continue; tot++; if(!VIS(x,y)) continue; ex++;
    int px=PX(x),py=PY(y); u32 k= c[4]>2? 0x5d1c : 0x3b13; u8 e=c[10], q=c[11];
    caja(px,py,7,7,0,k);
    int gd= x<15 && c[4]>6 && c[20]==c[4] && c[16]==1 && VIS(x+1,y), gb= y<23 && c[4]>6 && c[0x104]==c[4] && c[0x100]==1 && VIS(x,y+1);
    if(gd) caja(px+7,py,1,gb?8:7,0,k); else if(e&8) caja(px+7,py+2,1,3,0,(q&8)&&!(q&0x80)?AM:k);
    if(gb) caja(px,py+7,7,1,0,k); else if(e&4) caja(px+2,py+7,3,1,0,(q&4)&&!(q&0x40)?AM:k);
  }
  for(i=0;i<8;i++){ int o=0x7e80a0+i*0x168; if(!I(o)) continue;
    int cx=((int)*(float*)(o+0x150)+600), cz=((int)*(float*)(o+0x158)+600); if(cx<0||cz<0) continue;
    for(x=0;cx>=1200;x++) cx-=1200; for(y=0;cz>=1200;y++) cz-=1200;
    if(x<16&&y<24&&VIS(x,y)) caja(PX(x)+1,PY(y)+1,5,5,0,0xfc00); }
  x=*(u8*)(CAMPO+0x46); y=*(u8*)(CAMPO+0x47); if(x<16&&y<24&&VIS(x,y)) caja(PX(x)+1,PY(y)+1,5,5,0,VE);
  i=EST[5]; if(i>>16){ x=i&15; y=i>>8&31; caja(PX(x)-1,PY(y)-1,9,9,0,BL); caja(PX(x)+1,PY(y)+1,5,5,0,RJ); }
  int d=0,n=p; while(n>=20){ n-=20; d++; }
  if(d==0) n-=5; if(d==6) n-=2;
  caja(160,38,152,30,8,NG); sprintf_(b,(const char*)0x4b3754,EST[3]); texto(cen(160,152,1,b),43,1,AM,b);
  caja(160,72,152,46,8,NG); const char*m=lista(T_MZ,d); x=ancho(1,m)<136; texto(cen(160,152,x,m),x?76:79,x,AM,m);
  if(n>0){ sprintf_(b,T_PI,n); texto(cen(160,152,1,b),96,1,BL,b); }
  caja(160,121,152,38,8,NG); i=tot?ex*100:0; n=0; while(tot&&i>=tot){ i-=tot; n++; }
  sprintf_(b,T_EX,n); texto(cen(160,152,0,b),125,0,BL,b); caja(172,145,128,7,3,GR); if(n) caja(172,145,3+n+(n>>2),7,3,VE);
  leyenda();
}
A __attribute__((used)) int dib1(void){ char b[64]; int p=EST[4]-1; if(p>=0&&p<160){ laberinto(p,b); return 1; } return 0; }
A __attribute__((used)) void dibuja(void){ char b[64]; clima(EST[1],b); vinculos(); }
A __attribute__((naked,used)) void tramp(void){ __asm__("push {r4,lr}\n bl dib1\n cmp r0,#0\n pop {r4,lr}\n bne fin_dibujo\n ldr r2,[r8,#0x174]\n bx lr"); }
