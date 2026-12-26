// video.c : cinematicas SFD de la ISO (MPEG-1 + ADX) -> P4M de la 3DS (ETC1 400x240, sonido 32 kHz)
// P4M: 'P4MV', bloques, cuadros, imagenes, relleno hasta 64 | por bloque: n, tabla[15], relleno hasta 64, 16016 muestras estereo, n*51200
#define PLM_NO_STDIO
#define PL_MPEG_IMPLEMENTATION
#include "pl_mpeg.h"
#include <math.h>
// ---- hilos
typedef struct{ void(*f)(int,void*); void*d; int n; volatile long i; } Tarea;
#ifdef _WIN32
static DWORD WINAPI obrero(void*x){ Tarea*t=x; long i; while((i=InterlockedIncrement(&t->i)-1)<t->n) t->f(i,t->d); return 0; }
static int nucleos(void){ SYSTEM_INFO s; GetSystemInfo(&s); int n=s.dwNumberOfProcessors; return n<1?1:n>16?16:n; }
static void paralelo(void(*f)(int,void*),void*d,int n){ Tarea t={f,d,n,0}; HANDLE h[16]; int k=nucleos(),m=0; if(k>n) k=n; for(int i=1;i<k;i++) if((h[m]=CreateThread(0,8<<20,obrero,&t,0,0))) m++; obrero(&t); for(int i=0;i<m;i++){ WaitForSingleObject(h[i],INFINITE); CloseHandle(h[i]); } }
#else
#include <pthread.h>
static void*obrero(void*x){ Tarea*t=x; long i; while((i=__sync_fetch_and_add(&t->i,1))<t->n) t->f(i,t->d); return 0; }
static int nucleos(void){ long n=sysconf(_SC_NPROCESSORS_ONLN); return n<1?1:n>16?16:n; }
static void paralelo(void(*f)(int,void*),void*d,int n){ Tarea t={f,d,n,0}; pthread_t h[16]; pthread_attr_t a; pthread_attr_init(&a); pthread_attr_setstacksize(&a,8<<20); int k=nucleos(),m=0; if(k>n) k=n; for(int i=1;i<k;i++) if(!pthread_create(&h[m],&a,obrero,&t)) m++; obrero(&t); for(int i=0;i<m;i++) pthread_join(h[i],0); }
#endif
// ---- ETC1
static const int MO[8][2]={{2,8},{5,17},{9,29},{13,42},{18,60},{24,80},{33,106},{47,183}};
static int medio(const int*px,const uint8_t*id,const int*b,int*tab,uint32_t*bits){ // mejor tabla para 8 pixeles con el color base b
    int s[8],e0=0,me=1<<30; for(int i=0;i<8;i++){ const int*p=px+3*id[i]; int r=p[0]-b[0],g=p[1]-b[1],a=p[2]-b[2]; s[i]=r+g+a; e0+=r*r+g*g+a*a; }
    for(int t=0;t<8;t++){ int a=MO[t][0],c=MO[t][1],e=e0; for(int i=0;i<8;i++){ int v=abs(s[i]),x=3*a*a-2*a*v,y=3*c*c-2*c*v; e+=x<y?x:y; } if(e<me){ me=e; *tab=t; } }
    int a=MO[*tab][0],c=MO[*tab][1]; uint32_t o=0; for(int i=0;i<8;i++){ int v=abs(s[i]),g=3*c*c-2*c*v<3*a*a-2*a*v,k=id[i]; if(g) o|=1u<<k; if(s[i]<0) o|=1u<<(16+k); } *bits=o; return me;
}
static uint64_t etc1(const int*px){ // px: 16 pixeles, indice x*4+y
    static const uint8_t ID[2][2][8]={{{0,1,2,3,4,5,6,7},{8,9,10,11,12,13,14,15}},{{0,1,4,5,8,9,12,13},{2,3,6,7,10,11,14,15}}};
    uint64_t mv=0; int me=1<<30;
    for(int fl=0;fl<2;fl++){
        int m[2][3],q[2][3],b[2][3]; for(int h=0;h<2;h++) for(int c=0;c<3;c++){ int s=0; for(int i=0;i<8;i++) s+=px[3*ID[fl][h][i]+c]; m[h][c]=s; q[h][c]=(s*31+1020)/2040; }
        int df=1; for(int c=0;c<3;c++){ int d=q[1][c]-q[0][c]; if(d<-4||d>3) df=0; }
        if(!df) for(int h=0;h<2;h++) for(int c=0;c<3;c++) q[h][c]=(m[h][c]*15+1020)/2040;
        int t[2],e=0; uint32_t w[2]; for(int h=0;h<2;h++){ for(int c=0;c<3;c++) b[h][c]=df?q[h][c]<<3|q[h][c]>>2:q[h][c]*17; e+=medio(px,ID[fl][h],b[h],&t[h],&w[h]); }
        if(e<me){ me=e; uint64_t v=(uint64_t)(w[0]|w[1])|(uint64_t)fl<<32|(uint64_t)df<<33|(uint64_t)t[1]<<34|(uint64_t)t[0]<<37;
            for(int c=0;c<3;c++) v|=df?(uint64_t)q[0][c]<<(59-8*c)|(uint64_t)((q[1][c]-q[0][c])&7)<<(56-8*c):(uint64_t)q[0][c]<<(60-8*c)|(uint64_t)q[1][c]<<(56-8*c); mv=v; }
    }
    return mv;
}
// pantalla de 400x240 RGB -> textura de 256x400 (girada) en ETC1
static void textura_etc1(const uint8_t*im,uint8_t*o){
    for(int ty=0;ty<400;ty+=8) for(int tx=0;tx<256;tx+=8) for(int s=0;s<4;s++){
        int by=ty+(s>>1)*4,bx=tx+(s&1)*4,px[48]; for(int x=0;x<4;x++) for(int y=0;y<4;y++){ int Y=bx+x; if(Y>239) Y=239; const uint8_t*p=im+(Y*400+by+y)*3; int*z=px+3*(x*4+y); z[0]=p[0]; z[1]=p[1]; z[2]=p[2]; }
        uint64_t v=etc1(px); for(int k=0;k<8;k++) *o++=v>>(8*k);
    }
}
// ---- SFD: separa imagen y sonido segun hace falta
typedef struct{ FILE*f; I64 pos,fin; uint8_t*a; size_t na,ca; uint8_t*b; plm_buffer_t*v; int mal; } Sfd;
static int paquete(Sfd*s,int*video){ // lee un paquete; 0 al terminar
    uint8_t h[6]; *video=0; if(s->pos+6>s->fin||salta(s->f,s->pos,SEEK_SET)||fread(h,1,6,s->f)!=6) return 0;
    if(h[0]||h[1]||h[2]!=1){ s->pos=(s->pos&~(I64)2047)+2048; return s->pos<s->fin; }
    if(h[3]==0xb9){ return 0; } if(h[3]==0xba){ s->pos+=12; return 1; }
    int n=h[4]<<8|h[5]; if(h[3]==0xe0||h[3]==0xc0){
        if(fread(s->b,1,n,s->f)!=(size_t)n) return 0; int k=0; while(k<n&&s->b[k]==0xff) k++; if(k<n&&(s->b[k]&0xc0)==0x40) k+=2; if(k<n){ int c=s->b[k]>>4; k+=c==2?5:c==3?10:1; }
        if(k<n){ if(h[3]==0xe0){ plm_buffer_write(s->v,s->b+k,n-k); *video=1; } else{ if(s->na+n>s->ca){ s->ca=s->ca*2+(1<<20); s->a=realloc(s->a,s->ca); } memcpy(s->a+s->na,s->b+k,n-k); s->na+=n-k; } } }
    s->pos+=6+n; return 1;
}
static void masvideo(plm_buffer_t*b,void*u){ Sfd*s=u; int v; while(1){ if(!paquete(s,&v)){ plm_buffer_signal_end(b); return; } if(v) return; } }
// ---- ADX -> 32 kHz estereo
typedef struct{ int16_t*p; int n; } Son; // n muestras por canal
static Son adx(const uint8_t*d,size_t n){
    Son r={0,0}; if(n<32||d[0]!=0x80) return r; int ini=(d[2]<<8|d[3])+4,bs=d[5],ch=d[7],fr=d[8]<<24|d[9]<<16|d[10]<<8|d[11],tot=d[12]<<24|d[13]<<16|d[14]<<8|d[15],co=d[16]<<8|d[17]; if(bs!=18||ch<1||ch>2||fr<8000) return r;
    double z=cos(2*3.14159265358979*co/fr),a=sqrt(2)-z,b=sqrt(2)-1,c=(a-sqrt((a+b)*(a-b)))/b; int c1=floor(c*8192),c2=floor(-c*c*4096); int m=(int)((n-ini)/(18*ch))*32; if(m>tot) m=tot; if(m<=0) return r;
    float*w[2]={calloc(m+64,4),calloc(m+64,4)}; int h[2][2]={{0}}; const uint8_t*q=d+ini;
    for(int i=0;i<m;i+=32) for(int k=0;k<ch;k++,q+=18){ if(q+18>d+n) break; int sc=(q[0]<<8|q[1])&0x1fff; if(q[0]&0x80) sc=0; else sc++; for(int j=0;j<32;j++){ int v=q[2+j/2]; v=j&1?v&15:v>>4; if(v>7) v-=16; int x=v*sc+((c1*h[k][0]+c2*h[k][1])>>12); x=x>32767?32767:x<-32768?-32768:x; h[k][1]=h[k][0]; h[k][0]=x; w[k][i+j]=x; } }
    if(ch==1) memcpy(w[1],w[0],4*m);
    int N=(int)((I64)m*32000/fr); r.p=malloc(N*4+4); r.n=N; double ra=fr/32000.,cu=ra>1?1/ra:1; enum{T=16}; int R=(int)ceil(T/cu);
    static float tb[1024][64]; if(R>31) R=31; // filtro sinc con ventana, 1024 fases
    for(int f=0;f<1024;f++){ double s=0; for(int j=0;j<2*R;j++){ double x=j-R+1-f/1024.,y=x*cu*3.14159265358979,v=(fabs(y)<1e-9?1:sin(y)/y)*(fabs(x)<R?.5+.5*cos(3.14159265358979*x/R):0); tb[f][j]=v; s+=v; } for(int j=0;j<2*R;j++) tb[f][j]/=s; }
    for(int i=0;i<N;i++){ double x=i*ra; int e=(int)x,f=(int)((x-e)*1024); for(int k=0;k<2;k++){ float s=0; for(int j=0;j<2*R;j++){ int q2=e+j-R+1; if(q2>=0&&q2<m) s+=w[k][q2]*tb[f][j]; } s=roundf(s); r.p[2*i+k]=s>32767?32767:s<-32768?-32768:s; } }
    free(w[0]); free(w[1]); return r;
}
// ---- un video
#ifndef UMBRAL
#define UMBRAL .5
#endif
#ifndef VX0
#define VX0 0.
#define VY0 42.
#define VX1 640.
#define VY1 406.
#endif
typedef struct{ uint8_t*im[15]; uint8_t*o; } Lote;
static void hazetc(int i,void*x){ Lote*l=x; textura_etc1(l->im[i],l->o+i*51200); }
// reduce el cuadro YUV a 400x240 promediando el area de cada pixel
static int EJ[2][400][8],EN[2][400]; static float EP[2][400][8];
static void eje(int k,double a,double b,int n,int mx){ for(int i=0;i<n;i++){ double u=a+(b-a)*i/n,v=a+(b-a)*(i+1)/n; int c=0; float s=0; for(int j=(int)floor(u);j<v&&c<8;j++){ double p=fmin(v,j+1)-fmax(u,j); if(p<=1e-6) continue; EJ[k][i][c]=j<0?0:j>=mx?mx-1:j; EP[k][i][c++]=p; s+=p; } EN[k][i]=c; for(int j=0;j<c;j++) EP[k][i][j]/=s; } }
typedef struct{ plm_frame_t*f; uint8_t*o; } Red;
static void filas(int g,void*x){ Red*r=x; plm_frame_t*f=r->f; for(int y=g*16;y<g*16+16;y++) for(int i=0;i<400;i++){ float Y=0,U=0,V=0; for(int b=0;b<EN[1][y];b++){ int l=EJ[1][y][b]; const uint8_t*py=f->y.data+l*f->y.width,*pu=f->cb.data+(l>>1)*f->cb.width,*pv=f->cr.data+(l>>1)*f->cr.width; for(int a=0;a<EN[0][i];a++){ int c=EJ[0][i][a]; float p=EP[1][y][b]*EP[0][i][a]; Y+=p*py[c]; U+=p*pu[c>>1]; V+=p*pv[c>>1]; } }
    Y=(Y-16)*1.164383f; U-=128; V-=128; float c[3]={Y+1.596027f*V,Y-.391762f*U-.812968f*V,Y+2.017232f*U}; uint8_t*o=r->o+(y*400+i)*3; for(int k=0;k<3;k++) o[k]=c[k]<0?0:c[k]>255?255:(uint8_t)(c[k]+.5f); } }
static int distinto(const uint8_t*a,const uint8_t*b){ I64 s=0; for(int i=0;i<288000;i++){ int d=a[i]-b[i]; s+=d*d; } return s>(I64)(288000*UMBRAL); }
static int video(FILE*f,I64 pos,I64 n,const C*tmp,const C*fin,void(*av)(I64)){
    Sfd s={f,pos,pos+n}; s.b=malloc(65536); s.v=plm_buffer_create_with_capacity(1<<20); plm_buffer_set_load_callback(s.v,masvideo,&s); FILE*g=abre(tmp,"wb"); int ok=0; uint8_t*buf=0; Son so={0,0};
    plm_video_t*v=plm_video_create_with_buffer(s.v,0); if(!g||!v||!plm_video_has_header(v)) goto fuera;
    int W=plm_video_get_width(v),H=plm_video_get_height(v); eje(0,VX0*W/640,VX1*W/640,400,W); eje(1,VY0*H/448,VY1*H/448,240,H);
    enum{IM=288000}; buf=malloc(15*IM+IM+15*51200); uint8_t*ult=buf+15*IM; Lote l; l.o=ult+IM; uint32_t nb=0,nf=0,np=0; uint8_t h[64]={0}; if(fwrite(h,1,64,g)!=64) goto fuera;
    // el sonido se decodifica al final: se deja su hueco y se rellena
    I64*oc=malloc(8*20000); int acaba=0,hay=0; I64 an=pos,fp=64;
    while(!acaba){ int c=0,k=0; uint8_t t[64]={0}; 
        for(;k<15;k++){ plm_frame_t*q=plm_video_decode(v); if(!q){ acaba=1; break; } Red r={q,buf+c*IM}; paralelo(filas,&r,15);
            const uint8_t*ant=c?buf+(c-1)*IM:ult; if((c==0)||distinto(r.o,ant)){ l.im[c]=r.o; c++; } t[1+k]=c-1; nf++; }
        if(!k) break; for(int i=k;i<15;i++) t[1+i]=c-1; t[0]=c; paralelo(hazetc,&l,c); (void)hay; oc[nb++]=fp; np+=c; memset(h,0,64);
        if(fwrite(t,1,64,g)!=64||salta(g,64064,SEEK_CUR)||fwrite(l.o,51200,c,g)!=(size_t)c) goto fuera2; fp+=64+64064+(I64)c*51200; av(s.pos-an); an=s.pos; if(cancela||nb>=20000) goto fuera2; }
    { int x; while(paquete(&s,&x)); } so=adx(s.a,s.na); uint8_t*z=malloc(64064);
    for(uint32_t i=0;i<nb;i++){ memset(z,0,64064); I64 a=(I64)i*16016; if(a<so.n) memcpy(z,so.p+2*a,4*(so.n-a<16016?so.n-a:16016)); if(salta(g,oc[i]+64,SEEK_SET)||fwrite(z,1,64064,g)!=64064){ free(z); goto fuera2; } } free(z);
    memcpy(h,"P4MV",4); memcpy(h+4,&nb,4); memcpy(h+8,&nf,4); memcpy(h+12,&np,4); if(!salta(g,0,SEEK_SET)&&fwrite(h,1,64,g)==64) ok=nb>0;
fuera2: free(oc);
fuera: if(g){ if(ok) aldisco(g); if(fclose(g)) ok=0; } if(ok) ok=!mueve(tmp,fin); if(!ok) borra(tmp); if(v) plm_video_destroy(v); plm_buffer_destroy(s.v); free(s.a); free(s.b); free(so.p); free(buf); return ok;
}
