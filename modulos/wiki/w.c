// Wiki de Personas en la pantalla de abajo
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned u32;
extern void texto(int x,int y,int f,u32 c,const char*s); extern int ancho(int f,const char*s); extern void caja(int x,int y,int w,int h,int r,u32 c);
extern int sprintf_(char*,const char*,...); extern int arcano(int id); extern const char*lista(const char*s,int n);
extern void*abre(const char*,const char*); extern int cierra(void*); extern int salta(void*,int,int); extern u32 lee(void*,u32,u32,void*); extern u32 graba(const void*,u32,u32,void*);
extern void*pide(u32); extern void copia(void*,const void*,u32); extern void vacia(void*,u32); extern u8*pantalla(int,int,u16*,u16*);
#define I(a) (*(volatile int*)(a))
typedef struct{ u32 pos; u16 id; u8 arc,niv; } FICHA;
#define LH 208
#define MW 148
#define MH 182
typedef struct{ int listo,n,sel,todos,salt,cua,vista,tick; FICHA*f; u8*buf; void*h; u32 mayor; u32 bits[8]; u16 pal[256]; u32 of[25]; int ent,ley; u8*lam; u16 lp[256]; } WK;
#define W ((WK*)0x98ed00)
#define TAB I(0x940b74)
#define REDIB I(0x939068)
#define FUERA (*(u8**)0x940d9c)
#define CUADRO I(0x939048)
#define NG 0x1081
#define AM 0xfee0
#define BL 0xffff
#define GR 0x4206
#define FD 0x2945
static const char AR[]="sdmc:/3ds/Persona4Port/wiki.bin", SV[]="sdmc:/3ds/Persona4Port/wiki.sav";
#define TIENE(id) (W->bits[(id)>>5]>>((id)&31)&1)
static int vale(int i){ return W->todos||TIENE(W->f[i].id); }
static int mueve(int i,int d){ int k; for(k=0;k<W->n;k++){ i+=d; if(i<0) i=W->n-1; if(i>=W->n) i=0; if(vale(i)) return i; } return -1; }
static void carga(void){
  W->listo=-1; W->h=abre(AR,"rb"); if(!W->h) return;
  u32 c[4]; if(lee(c,1,16,W->h)!=16||c[0]!=0x324b4957||c[1]>255||c[2]>65536) return;
  W->n=c[1]; W->mayor=c[2]; W->f=pide(W->n*sizeof(FICHA)); W->buf=pide(W->mayor); W->lam=pide(320*LH); if(!W->f||!W->buf||!W->lam) return;
  if(lee(W->f,1,W->n*sizeof(FICHA),W->h)!=W->n*sizeof(FICHA)) return;
  W->listo=1; W->ley=-1; W->sel=mueve(-1,1);
}
static void elige(int i){ W->sel=i; W->cua=0; W->ley=-1; REDIB=1; }
// pinta el cuadro ya leido sobre la lamina, en una pantalla de 240 de alto por columnas; s = columnas que aun no han entrado
static void modelo(u8*fb,int s){
  u16 col[MH]; const u8*p=W->buf,*e=W->buf+W->mayor; int x,y,k;
  for(x=-s;x<MW;x++){
    if(x>=0){ const u8*l=W->lam+x*LH+LH-MH; for(y=0;y<MH;y++) col[y]=W->lp[l[y]]; }
    y=0; while(p<e&&(k=*p++)){ if(k<128) y+=k; else if(x<0) p+=k-127; else for(k-=127;k&&p<e;k--,p++) if(y<MH) col[y++]=W->pal[*p]; }
    if(x>=0){ if(x+s>=MW) p=e; copia(fb+x*480+2*(LH-MH),col,2*MH); }
  }
}
static int trae(void){ // lee el cuadro actual de la ficha elegida
  FICHA*f=W->f+W->sel;
  if(W->ley!=W->sel){ if(salta(W->h,f->pos,0)||lee(W->lp,1,512,W->h)!=512||lee(W->lam,1,320*LH,W->h)!=320*LH||lee(W->pal,1,512,W->h)!=512||lee(W->of,1,100,W->h)!=100) return 0; W->ley=W->sel; }
  u32 a=W->of[W->cua],b=W->of[W->cua+1]; if(b<a||b-a>W->mayor) return 0;
  return !salta(W->h,f->pos+a,0) && lee(W->buf,1,b-a,W->h)==b-a;
}
static int hay(void){ int i,c=0; for(i=0;i<W->n;i++) c+=TIENE(W->f[i].id); return c; }
static void centro(int x,int y,u32 c,const char*t){ texto(x-(ancho(0,t)>>1),y,0,c,t); }
__attribute__((used)) void wdibuja(void){
  char b[32]; int x,y,n,k=0;
  if(!W->listo) carga();
  if(W->listo<0){ caja(8,38,304,199,8,NG); texto(20,100,0,BL,"Falta el archivo wiki.bin en la SD."); return; }
  if(W->sel<0||!vale(W->sel)) { W->sel=mueve(W->sel<0?-1:W->sel,1); W->cua=0; W->ley=-1; }
  if(W->sel<0){ caja(20,90,280,60,8,NG); centro(160,104,AM,"A\303\272n no has descubierto ninguna."); centro(160,122,BL,"Toca aqu\303\255 para verlas todas."); return; }
  if(W->ley!=W->sel) W->ent=6;
  if(!trae()) return;
  for(x=0;x<320;x++){ u16*d=(u16*)(FUERA+x*480); const u8*l=W->lam+x*LH; for(y=0;y<LH;y++) d[y]=W->lp[l[y]]; }
  if(!W->ent) modelo(FUERA,0);
  for(n=0;n<=W->sel;n++) k+=vale(n); y=hay();
  sprintf_(b,"%d/%d",k,W->todos?W->n:y); centro(65,221,BL,b);
  centro(186,221,NG,W->todos?"Descubiertas":"Ver todas"); centro(280,221,BL,"Saltos");
  if(!W->todos){ sprintf_(b,"%d",y); centro(228,102,NG,b); sprintf_(b,"de %d",W->n); centro(228,114,NG,b); }
  else if(TIENE(W->f[W->sel].id)){ centro(228,102,0x0440,"Ya la"); centro(228,114,0x0440,"viste"); }
  else { centro(228,102,0xc000,"Sin"); centro(228,114,0xc000,"ver"); }
  W->tick=0;
}
__attribute__((used)) int wtoca(int x,int y){
  if(TAB!=1) return 0;
  if(W->salt){ if(y<32&&x>=107&&x<213){ W->salt=0; REDIB=1; return 1; } return 0; }
  if(y<32||W->listo<=0) return 0;
  if(W->sel<0){ W->todos=1; REDIB=1; return 1; }
  if(y>=212&&x>=242){ W->salt=1; REDIB=1; return 1; }
  if(y>=212&&x>=134){ W->todos=!W->todos; elige(W->sel); return 1; }
  if(x<150){ int i=mueve(W->sel,x<65?-1:1); if(i>=0) elige(i); }
  return 1;
}
static const u8 ALI[7]={1,7,2,6,4,10,17};
static int apunta(int id){ if(id<1||id>255||TIENE(id)) return 0; W->bits[id>>5]|=1u<<(id&31); return 1; }
static void busca(void){
  int i,j,c=0; void*h;
  if(!W->vista){ W->vista=1; h=abre(SV,"rb"); if(h){ u32 t[8]; if(lee(t,1,32,h)==32) for(i=0;i<8;i++) W->bits[i]|=t[i]; cierra(h); } }
  for(i=0;i<12;i++){ u16*p=(u16*)(0x797f8c+i*0x30); if(p[0]&1) c|=apunta(p[1]); }
  for(i=1;i<208;i++){ u16*p=(u16*)(0x7981cc+i*0x30); if((p[0]&1)&&p[1]==i) c|=apunta(i); }
  for(i=0;i<21;i++){ int id=*(u16*)(0x797414+i*16); if(!id) continue; int a=arcano(id)-1;
    for(j=0;j<7;j++) if(ALI[j]==a){ u16*p=(u16*)(0x796ea0+j*0x88); if((p[2]&1)&&p[3]>=192&&p[3]<208) c|=apunta(p[3]); } }
  if(c){ h=abre(SV,"wb"); if(h){ graba(W->bits,1,32,h); cierra(h); } if(TAB==1&&!W->salt) REDIB=1; }
}
__attribute__((used)) void wpaso(void){
  int c=CUADRO; if((c&63)==9&&c>300) busca();
  if(TAB!=1||W->salt||W->listo<=0||W->sel<0||REDIB) return;
  static const u8 E[6]={0,4,14,36,72,112};
  if(W->ent) W->ent--; else { if(++W->tick<6) return; W->tick=0; if(++W->cua>=24) W->cua=0; }
  if(!trae()) return;
  u8*fb=pantalla(1,0,0,0); if(!fb) return; modelo(fb,E[W->ent]); vacia(fb,MW*480);
}
