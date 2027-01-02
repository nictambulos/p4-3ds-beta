// Persona 4 (PS2) -> 3DS: prepara la SD a partir de tu propia ISO. No incluye ni descarga nada del juego.
// Hecho por Claude (IA de Anthropic). Windows: ventana, o "P4Preparar.exe ISO SD [3DSX]". Linux/Mac: ./p4preparar ISO SD [3DSX]
#define _FILE_OFFSET_BITS 64
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdarg.h>
#ifdef _WIN32
#define UNICODE
#define _UNICODE
#include <windows.h>
#include <io.h>
#include <commdlg.h>
#include <shlobj.h>
#include <commctrl.h>
typedef wchar_t C; typedef __int64 I64;
#define T(x) L##x
#define abre(p,m) _wfopen(p,L##m)
#define salta _fseeki64
#define donde _ftelli64
#define junta(d,n,a,b) _snwprintf(d,n,L"%ls\\%ls",a,b)
#define borra(p) DeleteFileW(p)
#define crea(p) CreateDirectoryW(p,0)
static int mueve(const C*a,const C*b){ return MoveFileExW(a,b,MOVEFILE_REPLACE_EXISTING|MOVEFILE_WRITE_THROUGH)?0:-1; }
static int existe(const C*p){ return GetFileAttributesW(p)!=INVALID_FILE_ATTRIBUTES; }
static I64 libre(const C*p){ ULARGE_INTEGER u; return GetDiskFreeSpaceExW(p,&u,0,0)?(I64)u.QuadPart:-1; }
static void aldisco(FILE*f){ fflush(f); FlushFileBuffers((HANDLE)_get_osfhandle(_fileno(f))); }

#else
#include <sys/stat.h>
#include <sys/statvfs.h>
#include <unistd.h>
typedef char C; typedef long long I64;
#define T(x) x
#define abre(p,m) fopen(p,m)
#define salta fseeko
#define donde ftello
#define junta(d,n,a,b) snprintf(d,n,"%s/%s",a,b)
#define borra(p) unlink(p)
#define crea(p) mkdir(p,0755)
#define mueve(a,b) rename(a,b)
static int existe(const C*p){ return !access(p,F_OK); }
static I64 libre(const C*p){ struct statvfs v; return statvfs(p,&v)?-1:(I64)v.f_bavail*v.f_frsize; }
static void aldisco(FILE*f){ fflush(f); fsync(fileno(f)); }
#endif
#define RUTA 1024
#define TR (1<<20)
static volatile int cancela; static void avance(int milesimas); static void di(const char*f,...);

static uint32_t tc[256];
static uint32_t crc(uint32_t c,const uint8_t*p,size_t n){ if(!tc[1]) for(int i=0;i<256;i++){ uint32_t x=i; for(int k=0;k<8;k++) x=x&1?x>>1^0xedb88320u:x>>1; tc[i]=x; } c=~c; while(n--) c=tc[(c^*p++)&255]^c>>8; return ~c; }
static uint32_t l4(const uint8_t*p){ return p[0]|p[1]<<8|p[2]<<16|(uint32_t)p[3]<<24; }

typedef struct{ const char*n; const C*w; I64 bien; I64 pos,tam; } Arch;
static Arch A[4]={{"DATA.CVM",T("DATA.CVM"),3001540608LL},{"BTL.CVM",T("BTL.CVM"),321630208LL},{"BGM.CVM",T("BGM.CVM"),248064000LL},{"ENV.CVM",T("ENV.CVM"),26005504LL}};
static I64 idpos; static uint32_t idtam;
static int igual(const uint8_t*p,int n,const char*s){ int k=strlen(s); if(n<k||(n>k&&p[k]!=';')) return 0; for(int i=0;i<k;i++) if((p[i]>='a'&&p[i]<='z'?p[i]-32:p[i])!=s[i]) return 0; return 1; }
static void carpeta(FILE*f,uint32_t lba,uint32_t tam,int h){
    if(h>6||!tam||tam>(4u<<20)) return; uint8_t*b=malloc(tam); if(!b) return;
    if(!salta(f,(I64)lba*2048,SEEK_SET)&&fread(b,1,tam,f)==tam) for(uint32_t i=0;i+34<=tam;){
        uint8_t*r=b+i; int L=r[0]; if(!L){ i=(i/2048+1)*2048; continue; } if(L<34||i+L>tam||33+r[32]>L) break;
        uint32_t p=l4(r+2),t=l4(r+10);
        if(r[25]&2){ if(!(r[32]==1&&r[33]<2)) carpeta(f,p,t,h+1); }
        else{ for(int k=0;k<4;k++) if(igual(r+33,r[32],A[k].n)&&!A[k].tam){ A[k].pos=(I64)p*2048; A[k].tam=t; } if(igual(r+33,r[32],"SYSTEM.CNF")){ idpos=(I64)p*2048; idtam=t; } }
        i+=L;
    }
    free(b);
}
static I64 hecho,total; static uint8_t*bu;
static void paso(I64 n){ hecho+=n; avance(total?(int)(hecho*1000/total):0); }
static I64 mide(const C*p){ FILE*f=abre(p,"rb"); if(!f) return -1; salta(f,0,SEEK_END); I64 n=donde(f); fclose(f); return n; }

// copia n bytes de f (desde pos) a CARPETA/nombre por un .tmp; luego lo relee y compara
static int copia(FILE*f,I64 pos,I64 n,const C*car,const C*nom,const char*vis){
    C fin[RUTA],tmp[RUTA],t2[80]; junta(fin,RUTA,car,nom);
#ifdef _WIN32
    _snwprintf(t2,80,L"%ls.tmp",nom);
#else
    snprintf(t2,80,"%s.tmp",nom);
#endif
    junta(tmp,RUTA,car,t2); di("Copiando %s...",vis);
    FILE*o=abre(tmp,"wb"); if(!o){ di("ERROR: no puedo escribir en esa carpeta. \xc2\xbfLa SD est\xc3\xa1 bloqueada?"); return 0; }
    uint32_t c=0,d=0; I64 q=n; int ok=!salta(f,pos,SEEK_SET);
    while(ok&&q&&!cancela){ size_t k=q>TR?TR:(size_t)q; if(fread(bu,1,k,f)!=k){ di("ERROR: la ISO est\xc3\xa1 cortada o da\xc3\xb1""ada (se acab\xc3\xb3 en %s).",vis); ok=0; break; } c=crc(c,bu,k); if(fwrite(bu,1,k,o)!=k){ di("ERROR: fallo al escribir %s. \xc2\xbfSD llena o da\xc3\xb1""ada?",vis); ok=0; break; } q-=k; paso(k); }
    if(ok&&!cancela) aldisco(o); if(fclose(o)&&ok){ di("ERROR: fallo al escribir %s.",vis); ok=0; }
    if(ok&&!cancela){ di("Comprobando %s...",vis); o=abre(tmp,"rb"); q=n; if(!o) ok=0; while(ok&&q&&!cancela){ size_t k=q>TR?TR:(size_t)q; if(fread(bu,1,k,o)!=k){ ok=0; break; } d=crc(d,bu,k); q-=k; paso(k); } if(o) fclose(o); if(!cancela&&(!ok||c!=d)){ di("ERROR: %s no qued\xc3\xb3 bien grabado. Prueba otra vez o con otra SD.",vis); ok=0; } }
    if(cancela) ok=0; if(ok&&mueve(tmp,fin)){ di("ERROR: no pude poner el nombre final a %s.",vis); ok=0; }
    if(!ok) borra(tmp); return ok;
}
static uint8_t*lee(const C*p,uint32_t*n){ FILE*f=abre(p,"rb"); if(!f) return 0; salta(f,0,SEEK_END); I64 t=donde(f); uint8_t*b=0; if(t>0&&t<(64<<20)&&(b=malloc(t))){ salta(f,0,SEEK_SET); if(fread(b,1,t,f)!=(size_t)t){ free(b); b=0; } *n=t; } fclose(f); return b; }
static int graba(const C*car,const C*nom,const C*tmpn,const uint8_t*b,uint32_t n){ C a[RUTA],z[RUTA]; junta(a,RUTA,car,tmpn); junta(z,RUTA,car,nom); FILE*f=abre(a,"wb"); if(!f) return 0; int ok=fwrite(b,1,n,f)==n; if(ok) aldisco(f); if(fclose(f)) ok=0; uint32_t m=0; uint8_t*r=ok?lee(a,&m):0; ok=r&&m==n&&!memcmp(r,b,n); free(r); if(ok) ok=!mueve(a,z); if(!ok) borra(a); return ok; }
// 1 = programa puesto; 0 = falta; -1 = no es el que toca
static int ciaok; // P4.cia quedo en la raiz de la SD
#include "video.c"
#include "wiki.c"
__asm__(".data\n.globl p4_datos\np4_datos:\n.incbin \"datos.z\"\n.text\n"); extern const uint8_t p4_datos[];
// descompresor deflate minimo
typedef struct{ const uint8_t*p; uint32_t b; int n; } Bi; static int bi(Bi*s,int k){ while(s->n<k){ s->b|=(uint32_t)*s->p++<<s->n; s->n+=8; } int v=s->b&((1u<<k)-1); s->b>>=k; s->n-=k; return v; }
typedef struct{ uint16_t c[16],s[288]; } Huf; static void huf(Huf*h,const uint8_t*l,int n){ uint16_t o[16]; memset(h->c,0,32); for(int i=0;i<n;i++) h->c[l[i]]++; h->c[0]=0; o[1]=0; for(int i=1;i<15;i++) o[i+1]=o[i]+h->c[i]; for(int i=0;i<n;i++) if(l[i]) h->s[o[l[i]]++]=i; }
static int sim(Bi*s,Huf*h){ int c=0,f=0,x=0; for(int l=1;l<16;l++){ c|=bi(s,1); int n=h->c[l]; if(c-n<f) return h->s[x+c-f]; x+=n; f=(f+n)<<1; c<<=1; } return 256; }
static uint8_t*saca1(int k,uint32_t*tam){ const uint8_t*c=p4_datos,*p=c+64; for(int i=0;i<k;i++) p+=l4(c+8*i+4); uint32_t n=*tam=l4(c+8*k),o=0; uint8_t*d=malloc(n+300); Bi s={p,0,0}; int fin; if(!d) return 0;
    static const uint16_t LB[]={3,4,5,6,7,8,9,10,11,13,15,17,19,23,27,31,35,43,51,59,67,83,99,115,131,163,195,227,258},DB[]={1,2,3,4,5,7,9,13,17,25,33,49,65,97,129,193,257,385,513,769,1025,1537,2049,3073,4097,6145,8193,12289,16385,24577}; static const uint8_t LE[]={0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0},DE[]={0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13},OR[]={16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15};
    do{ fin=bi(&s,1); int t=bi(&s,2); if(!t){ s.p-=s.n/8; s.b=s.n=0; int m=s.p[0]|s.p[1]<<8; memcpy(d+o,s.p+4,m); s.p+=4+m; o+=m; continue; } uint8_t l[320]={0}; Huf A,B; if(t==1){ for(int i=0;i<288;i++) l[i]=i<144?8:i<256?9:i<280?7:8; huf(&A,l,288); memset(l,5,30); huf(&B,l,30); }
        else{ int a=bi(&s,5)+257,b=bi(&s,5)+1,e=bi(&s,4)+4; for(int i=0;i<e;i++) l[OR[i]]=bi(&s,3); huf(&A,l,19); for(int i=0;i<a+b;){ int x=sim(&s,&A); if(x<16) l[i++]=x; else{ int v=x==16?l[i-1]:0,r=x==16?3+bi(&s,2):x==17?3+bi(&s,3):11+bi(&s,7); while(r--&&i<320) l[i++]=v; } } uint8_t m[32]={0}; memcpy(m,l+a,b); huf(&A,l,a); huf(&B,m,b); }
        while(1){ int x=sim(&s,&A); if(x==256) break; if(x<256) d[o++]=x; else{ x-=257; int m=LB[x]+bi(&s,LE[x]),y=sim(&s,&B),q=DB[y]+bi(&s,DE[y]); while(m--){ d[o]=d[o-q]; o++; } } if(o>n) break; } }while(!fin&&o<n); if(o!=n){ free(d); return 0; } return d; }
static uint8_t*saca(int k,uint32_t*n){ uint8_t*d=saca1(k,n); if(d&&k<6&&k&1){ uint32_t m; uint8_t*a=saca1(k-1,&m); if(!a){ free(d); return 0; } for(uint32_t i=0;i<m&&i<*n;i++) d[i]^=a[i]; free(a); } return d; }
static int ingles;
// ---- archivos de dentro de un CVM
typedef struct{ char n[32]; I64 p,t; } Ent; static Ent*En; static int nE;
static void cvmdir(FILE*f,I64 b,uint32_t l,uint32_t t,int h){ if(h>8||t>4<<20) return; uint8_t*d=malloc(t); if(d&&!salta(f,b+(I64)l*2048,SEEK_SET)&&fread(d,1,t,f)==t) for(uint32_t q=0;q+33<t;){ int k=d[q]; if(!k){ q=(q/2048+1)*2048; continue; } int m=d[q+32]; if(q+k>t) break; if(m>1||d[q+33]>1){ uint32_t a=l4(d+q+2),s=l4(d+q+10); if(d[q+25]&2) cvmdir(f,b,a,s,h+1); else{ if(!(nE&1023)) En=realloc(En,(nE+1024)*sizeof(Ent)); Ent*e=En+nE++; int i=0; for(;i<m&&i<31&&d[q+33+i]!=';';i++) e->n[i]=d[q+33+i]; e->n[i]=0; e->p=b+(I64)a*2048; e->t=s; } } q+=k; } free(d); }
static void cvm(FILE*f,I64 pos){ uint8_t*b=malloc(1<<17); size_t n=0; if(!salta(f,pos,SEEK_SET)) n=fread(b,1,1<<17,f); for(size_t i=32768;i+2048<n;i++) if(!memcmp(b+i,"\1CD001",6)){ cvmdir(f,pos+i-32768,l4(b+i+158),l4(b+i+166),0); break; } free(b); }
static int busca(void*u,const char*n,I64*p,I64*t){ for(int i=0;i<nE;i++) if(!strcmp(En[i].n,n)){ *p=En[i].p; *t=En[i].t; return 1; } return 0; }
#define WIKIP (240<<20)
static void pasov(I64 n){ paso(4*n); }
static void avwiki(I64 n){ paso(WIKIP/201*n); }
static const char VI[21][4]={"001","002","003","004","005","006","007","008","009","010","011","012","014","015","016","017","018","019","020","OP1","OP2"};
static void nvid(int i,char*sfd,C*p,const C*car,const C*ext){ sprintf(sfd,"P4CT%s.SFD",VI[i]); C a[RUTA],n[32]={0}; junta(a,RUTA,car,T("movies")); for(int k=0;sfd[k]&&sfd[k]!='.';k++){ n[k]=sfd[k]; n[k+1]=0; } int k=0; while(n[k]) k++; for(int j=0;j<5;j++) n[k+j]=ext[j]; junta(p,RUTA,a,n); }
static int videobien(const C*p){ FILE*f=abre(p,"rb"); uint8_t h[16]; if(!f) return 0; int ok=fread(h,1,16,f)==16&&!memcmp(h,"P4MV",4); fclose(f); return ok&&mide(p)==64+(I64)l4(h+4)*64128+(I64)l4(h+12)*51200; }
static int wikibien(const C*p,const uint8_t*lam){ FILE*f=abre(p,"rb"); if(!f) return 0; uint8_t h[24]; static uint8_t z[67072]; int ok=fread(h,1,24,f)==24&&!memcmp(h,"WIK3",4)&&l4(h+4)==l4(lam)&&!salta(f,l4(h+16),SEEK_SET)&&fread(z,1,67072,f)==67072&&!memcmp(z,lam+4+8*l4(lam),67072); fclose(f); return ok; }
// graba un archivo de dentro del programa; lo que hubiera antes queda como .bak (solo la primera vez)
static int pon(const C*car,const C*nom,const C*bakn,int k){
    C a[RUTA],z[RUTA]; junta(a,RUTA,car,nom); junta(z,RUTA,car,bakn); uint32_t m=0,n=0; uint8_t*b=saca(k,&n),*o=lee(a,&m); int ok=1; if(!b){ free(o); return 0; }
    if(!(o&&m==n&&!memcmp(o,b,n))){ if(o&&!existe(z)) ok=graba(car,bakn,T("Persona4Port.tmp"),o,m); if(ok) ok=graba(car,nom,T("Persona4Port.tmp"),b,n); }
    free(o); free(b); return ok;
}
static FILE*FB;
static int guion(FILE*f,const C*car){ // e2.bin = trozos de DATA y BTL de la ISO + bytes traducidos
    uint32_t n,N,o=0; uint8_t*g=saca(6,&n); if(!g) return 0; N=l4(g); uint8_t*d=malloc(N+16); uint32_t q=4; int ok=d!=0;
    while(ok&&q+12<=n){ uint32_t m=l4(g+q),l=l4(g+q+4),p=l4(g+q+8),c=l>>28; l&=0xfffffff; q+=12; if(q+m>n||(I64)o+m+l>N||c>1){ ok=0; break; } memcpy(d+o,g+q,m); q+=m; o+=m; if(l){ FILE*h=c&&FB?FB:f; if(salta(h,A[c].pos+p,SEEK_SET)||fread(d+o,1,l,h)!=l) ok=0; o+=l; } }
    ok=ok&&o==N&&crc(0,d,N)==0x18f66396; if(ok){ C a[RUTA]; uint32_t m=0; junta(a,RUTA,car,T("e2.bin")); uint8_t*v=lee(a,&m); if(!(v&&m==N&&!memcmp(v,d,N))) ok=graba(car,T("e2.bin"),T("Persona4Port.tmp"),d,N); free(v); } free(d); free(g); return ok;
}
// deja P4.cia (el icono) en la raiz de la SD; si no se puede, el juego sirve igual y se avisa
static void icono(const C*sd){ C a[RUTA]; uint32_t m=0,n=0; uint8_t*b=saca(7,&n),*o; ciaok=0; if(!b) return; junta(a,RUTA,sd,T("P4.cia")); o=lee(a,&m); ciaok=(o&&m==n&&!memcmp(o,b,n))||graba(sd,T("P4.cia"),T("P4cia.tmp"),b,n); free(o); free(b); }
static int programa(const C*car){ return pon(car,T("abajo.bin"),T("abajo_anterior.bak"),2+ingles)&&pon(car,T("Persona4Port.3dsx"),T("Persona4Port_anterior.bak"),ingles)?1:-1; }
// --- partidas: copia comprobada antes de tocar nada ---
#include <time.h>
#ifdef _WIN32
#define ndir(p) (GetFileAttributesW(p)!=INVALID_FILE_ATTRIBUTES&&GetFileAttributesW(p)&FILE_ATTRIBUTE_DIRECTORY)
#else
#include <dirent.h>
static int ndir(const C*p){ struct stat s; return !stat(p,&s)&&S_ISDIR(s.st_mode); }
#endif
typedef struct{ C n[256]; } Nom;
static int lista(const C*d,Nom**r){ Nom*v=0; int n=0;
#ifdef _WIN32
    C q[RUTA]; WIN32_FIND_DATAW w; junta(q,RUTA,d,L"*"); HANDLE h=FindFirstFileW(q,&w); if(h==INVALID_HANDLE_VALUE){ *r=0; return ndir(d)?0:-1; }
    do{ if(!wcscmp(w.cFileName,L".")||!wcscmp(w.cFileName,L"..")) continue; v=realloc(v,(n+1)*sizeof*v); wcsncpy(v[n].n,w.cFileName,255); v[n++].n[255]=0; }while(FindNextFileW(h,&w)); FindClose(h);
#else
    DIR*h=opendir(d); struct dirent*e; if(!h){ *r=0; return -1; }
    while((e=readdir(h))){ if(!strcmp(e->d_name,".")||!strcmp(e->d_name,"..")) continue; v=realloc(v,(n+1)*sizeof*v); snprintf(v[n++].n,256,"%s",e->d_name); } closedir(h);
#endif
    *r=v; return n; }
static int mismo(const C*a,const C*b){ FILE*f=abre(a,"rb"),*g=abre(b,"rb"); int ok=f&&g; static uint8_t x[65536],y[65536]; while(ok){ size_t n=fread(x,1,65536,f),m=fread(y,1,65536,g); if(n!=m||memcmp(x,y,n)||ferror(f)||ferror(g)) ok=0; if(!n) break; } if(f) fclose(f); if(g) fclose(g); return ok; }
static int duplica(const C*a,const C*b){ FILE*f=abre(a,"rb"),*g; if(!f) return 0; g=abre(b,"wb"); if(!g){ fclose(f); return 0; } static uint8_t x[65536]; size_t n; int ok=1; while((n=fread(x,1,65536,f))) if(fwrite(x,1,n,g)!=n){ ok=0; break; } if(ferror(f)) ok=0; aldisco(g); if(fclose(g)) ok=0; fclose(f); return ok&&mismo(a,b); }
// copia (o solo compara) a en b; devuelve cuantos archivos, -1 si algo falla o es distinto
static int arbol(const C*a,const C*b,int compara){ if(!ndir(a)) return compara?(mismo(a,b)?1:-1):(duplica(a,b)?1:-1); if(!compara) crea(b); Nom*v; int n=lista(a,&v),t=0; if(n<0) return -1; for(int i=0;i<n&&t>=0;i++){ C p[RUTA],q[RUTA]; junta(p,RUTA,a,v[i].n); junta(q,RUTA,b,v[i].n); int k=arbol(p,q,compara); t=k<0?-1:t+k; } free(v); return t; }
static const C*const MIO[3]={T("save"),T("ajustes.sav"),T("wiki.sav")};
static int mios(const C*a,const C*b,int compara){ int t=0; for(int i=0;i<3;i++){ C p[RUTA],q[RUTA]; junta(p,RUTA,a,MIO[i]); if(!existe(p)) continue; junta(q,RUTA,b,MIO[i]); int k=arbol(p,q,compara); if(k<0) return -1; t+=k; } return t; }
static int cuenta(const C*a){ C p[RUTA]; junta(p,RUTA,a,T("save")); return existe(p)?arbol(p,p,1):0; }
static int mayor(const C*a,const C*b){ while(*a&&*a==*b) a++,b++; return *a>*b; }
// deja en r la carpeta de la copia ("" si no hay partidas); 0 = no se pudo
static int guarda(const C*car,C*r){ C d[RUTA],p[RUTA],u[RUTA]; r[0]=u[0]=0; junta(d,RUTA,car,T("partidas_copia")); Nom*v; int n=lista(d,&v),k=-1; for(int i=0;i<n;i++) if(v[i].n[0]>='0'&&v[i].n[0]<='9'&&(k<0||mayor(v[i].n,v[k].n))) k=i; if(k>=0) junta(u,RUTA,d,v[k].n); free(v);
    int c=cuenta(car); if(c<0) return 0;
    if(!c&&u[0]&&cuenta(u)>0){ di("No hay partidas en la SD, pero s\xc3\xad una copia: la devuelvo a su sitio."); if(mios(u,car,0)<0) return 0; }
    if(!(c=mios(car,car,1))) return 1; if(c<0) return 0;
    if(u[0]&&mios(car,u,1)==c&&mios(u,car,1)==c){ junta(r,RUTA,d,T("")); for(int i=0;(r[i]=u[i]);i++); di("Tus partidas ya tienen copia."); return 1; }
    char t[32]; C w[32]; time_t h=time(0); strftime(t,32,"%Y%m%d-%H%M%S",localtime(&h)); int i=0; do w[i]=t[i]; while(t[i++]); C x[40]={'_'}; for(i=0;(x[i+1]=w[i]);i++);
    crea(d); junta(p,RUTA,d,x); if(mios(car,(crea(p),p),0)!=c) return 0; junta(r,RUTA,d,w); if(mueve(p,r)) return 0; di("Partidas y ajustes copiados en 3ds/Persona4Port/partidas_copia/%s",t); return 1; }
static void dondecar(C*car,const C*sd){ C p[RUTA]; junta(p,RUTA,sd,T("3ds")); junta(car,RUTA,p,T("Persona4Port")); }
static int instalado(const C*sd){ C c[RUTA],p[RUTA]; dondecar(c,sd); for(int i=0;i<4;i++){ junta(p,RUTA,c,A[i].w); if(mide(p)!=A[i].bien) return 0; } return 1; }
static int idioma(const C*sd){ C c[RUTA],p[RUTA]; dondecar(c,sd); junta(p,RUTA,c,T("idioma.txt")); FILE*f=abre(p,"rb"); char t[2]={0}; if(!f) return -1; int n=fread(t,1,2,f); fclose(f); return n!=2?-1:!memcmp(t,"en",2)?1:!memcmp(t,"es",2)?0:-1; }
static FILE*FB; // BTL.CVM suelto cuando se actualiza sin ISO
// 0 = todo listo; 1 = datos listos, falta el programa; 2 = error
static int prepara1(const C*iso,const C*sd){
    int act=!iso||!iso[0];
    uint8_t s[2048]; hecho=total=0; idtam=0; for(int i=0;i<4;i++) A[i].pos=A[i].tam=0; if(!bu) bu=malloc(TR);
    FILE*f=0; I64 falta=0; C car[RUTA],p[RUTA]; int raro=0;
    if(act){ if(!instalado(sd)){ di("ERROR: en esa SD no est\xc3\xa1 el juego completo. Elige tambi\xc3\xa9n tu ISO."); return 2; }
        di("El juego ya est\xc3\xa1 en la SD: actualizando sin ISO..."); dondecar(car,sd); for(int i=0;i<4;i++){ junta(p,RUTA,car,A[i].w); A[i].tam=mide(p); FILE*g=abre(p,"rb"); if(!g||fread(s,1,4,g)!=4||memcmp(s,"CVMH",4)){ di("ERROR: %s est\xc3\xa1 da\xc3\xb1""ado en la SD. Elige tambi\xc3\xa9n tu ISO.",A[i].n); if(g) fclose(g); if(f) fclose(f); return 2; } if(!i) f=g; else if(i==1) FB=g; else fclose(g); }
    }else{
    di("Abriendo la ISO..."); f=abre(iso,"rb"); if(!f){ di("ERROR: no puedo abrir la ISO."); return 2; }
    if(salta(f,16*2048,SEEK_SET)||fread(s,1,2048,f)!=2048||memcmp(s+1,"CD001",5)){ di("ERROR: ese archivo no es una ISO v\xc3\xa1lida. Si es .bin, .cso, .chd, .zip o .7z, convi\xc3\xa9rtelo o descompr\xc3\xadmelo a .iso primero."); fclose(f); return 2; }
    carpeta(f,l4(s+158),l4(s+166),0);
    char id[2049]={0}; if(idtam&&idtam<=2048&&!salta(f,idpos,SEEK_SET)&&fread(id,1,idtam,f)!=idtam) id[0]=0;
    if(!strstr(id,"SLUS_217.82")){ di("ERROR: esta ISO no es Persona 4 de PS2 americano (SLUS-21782). Con otra versi\xc3\xb3n el port no funciona."); fclose(f); return 2; }
    salta(f,0,SEEK_END); I64 fin=donde(f);
    for(int i=0;i<4;i++){
        if(!A[i].tam){ di("ERROR: en la ISO falta %s.",A[i].n); fclose(f); return 2; }
        if(A[i].pos+A[i].tam>fin){ di("ERROR: la ISO est\xc3\xa1 cortada: %s no est\xc3\xa1 entero.",A[i].n); fclose(f); return 2; }
        if(salta(f,A[i].pos,SEEK_SET)||fread(s,1,16,f)!=16||memcmp(s,"CVMH",4)){ di("ERROR: %s est\xc3\xa1 da\xc3\xb1""ado en la ISO.",A[i].n); fclose(f); return 2; }
        if(A[i].tam!=A[i].bien) raro=1;
    }
    }
    if(!existe(sd)){ di("ERROR: no encuentro la carpeta de la SD."); fclose(f); return 2; }
    junta(p,RUTA,sd,T("3ds")); crea(p); junta(car,RUTA,p,T("Persona4Port")); crea(car); if(!existe(car)){ di("ERROR: no puedo crear 3ds/Persona4Port en la SD."); fclose(f); return 2; }
    int pone[4]; for(int i=0;i<4;i++){ junta(p,RUTA,car,A[i].w); I64 t=mide(p); pone[i]=t!=A[i].tam; if(pone[i]){ falta+=A[i].tam; total+=2*A[i].tam; } }
    nE=0; cvm(f,A[0].pos); cvm(FB?FB:f,A[1].pos); C mv[RUTA]; junta(mv,RUTA,car,T("movies")); crea(mv); int hv[21],nv=0,hw; char sf[32]; I64 vp,vt; uint32_t ln; uint8_t*lam=saca(4+ingles,&ln); if(!lam){ di("ERROR: falta memoria."); fclose(f); return 2; }
    for(int i=0;i<21;i++){ nvid(i,sf,p,car,T(".P4M")); hv[i]=!videobien(p); if(hv[i]){ if(!busca(0,sf,&vp,&vt)){ di("ERROR: en la ISO falta la cinem\xc3\xa1tica %s.",sf); fclose(f); free(lam); return 2; } nv++; falta+=vt*31/10; total+=vt*4; } }
    junta(p,RUTA,car,T("wiki.bin")); hw=!wikibien(p,lam); if(hw){ falta+=122<<20; total+=WIKIP; }
    I64 l=libre(car); if(l>=0&&l<falta+(16<<20)){ di("ERROR: no hay sitio en la SD: hacen falta %d MB libres y quedan %d MB.",(int)(falta>>20)+16,(int)(l>>20)); fclose(f); free(lam); return 2; }
    for(int i=0;i<4;i++){ if(!pone[i]){ di("%s ya estaba en la SD.",A[i].n); continue; } if(!copia(f,A[i].pos,A[i].tam,car,A[i].w,A[i].n)){ fclose(f); if(cancela) di("Cancelado. Puedes volver a empezar cuando quieras."); return 2; } }
    for(int i=0,k=0;i<21;i++) if(hv[i]){ C q[RUTA]; nvid(i,sf,p,car,T(".P4M")); nvid(i,sf,q,car,T(".TMP")); busca(0,sf,&vp,&vt); di("Convirtiendo cinem\xc3\xa1tica %d de %d...",++k,nv); if(!video(f,vp,vt,q,p,pasov)){ fclose(f); free(lam); di(cancela?"Cancelado. Lo que ya estaba hecho se aprovecha la pr\xc3\xb3xima vez.":"ERROR: no pude convertir %s.",sf); return 2; } }
    if(hw){ C q[RUTA]; di("Dibujando los Personas en 3D para la pantalla de abajo..."); junta(p,RUTA,car,T("wiki.bin")); junta(q,RUTA,car,T("wiki.tmp")); if(!wikibin(FB?FB:f,busca,0,lam,q,p,avwiki)){ fclose(f); free(lam); di(cancela?"Cancelado.":"ERROR: no pude crear la Wiki."); return 2; } }
    if(!ingles){ di("Traduciendo los di\xc3\xa1logos al espa\xc3\xb1ol..."); if(!guion(f,car)) di("Aviso: no pude traducir los di\xc3\xa1logos (los textos de esta ISO son distintos); saldr\xc3\xa1n en ingl\xc3\xa9s."); }
    free(lam); fclose(f); if(raro) di("Aviso: alg\xc3\xban archivo no mide lo mismo que el m\xc3\xado; puede que tu ISO est\xc3\xa9 modificada.");
    int r=programa(car); avance(1000);
    if(r==1){ graba(car,T("idioma.txt"),T("Persona4Port.tmp"),(const uint8_t*)(ingles?"en":"es"),2); icono(sd); return 0; }
    di("ERROR: no pude grabar el juego en la SD."); return 2;
}
#define AV1 "IMPORTANTE: si actualizas el repositorio para actualizar el juego, descarga y ejecuta otra vez el instalador nuevo. El instalador viejo pone el juego viejo."
#define AV2 "IMPORTANT: if you update the repo to update the game, download and run the new installer again. An old installer installs the old game."
// Aviso final: el juego no sale en el menu HOME hasta instalar P4.cia con FBI
#define FBI_ES "PARA QUE SALGA EL ICONO en el men\xc3\xba HOME (solo la primera vez): P4.cia ya est\xc3\xa1 en la SD. Exp\xc3\xbalsala con seguridad y en la 3DS abre FBI > SD > P4.cia > Install CIA."
#define FBI_EN "TO GET THE ICON on the HOME Menu (first time only): P4.cia is already on the SD card. Eject it safely, then on the 3DS open FBI > SD > P4.cia > Install CIA."
#define NO_ES "Aviso: no pude copiar P4.cia a la SD. Desc\xc3\xa1rgalo del repositorio, c\xc3\xb3pialo t\xc3\xba y en la 3DS abre FBI > SD > P4.cia > Install CIA (solo la primera vez)."
#define NO_EN "Warning: could not copy P4.cia to the SD card. Download it from the repo, copy it yourself, then on the 3DS open FBI > SD > P4.cia > Install CIA (first time only)."
// Dudas de quien ya lo tenia
#define YA_ES "\302\277YA TIENES EL ICONO en el men\303\272 HOME? No hace falta instalar P4.cia otra vez.\n\n\302\277USASTE UN INSTALADOR ANTERIOR? Este lleva la Beta 2.2: c\303\241mara con L y R en las mazmorras, botones de 3DS en los men\303\272s y avance autom\303\241tico que no corta las voces. Si no est\303\241s seguro de cu\303\241l tienes, actualiza con este."
#define YA_EN "ALREADY HAVE THE ICON on the HOME Menu? You don't need to install P4.cia again.\n\nUSED AN EARLIER INSTALLER? This one has Beta 2.2: dungeon camera on L and R, 3DS buttons in the menus, and auto-advance that no longer cuts off voices. If you are not sure which one you have, update with this one."
static int prepara(const C*iso,const C*sd){ di(AV1); di(AV2); C car[RUTA],r[RUTA]; r[0]=0; dondecar(car,sd); int ya=existe(car);
    if(ya){ di("Guardando una copia de tus partidas..."); if(!guarda(car,r)){ di("ERROR: no pude copiar tus partidas, as\xc3\xad que no he cambiado el juego. Mira si queda sitio en la SD."); return 2; } }
    int e=prepara1(iso,sd); if(FB){ fclose(FB); FB=0; }
    if(r[0]&&mios(r,car,1)<0&&(mios(r,car,0)<0)){ di("ERROR: revisa tus partidas; la copia buena est\xc3\xa1 en 3ds/Persona4Port/partidas_copia."); return 2; }
    if(!e) di("%s\n\n%s\n\n%s\n\n%s",ingles?(ya?"DONE: game updated, saves untouched.":"DONE: game installed."):(ya?"LISTO: juego actualizado en espa\xc3\xb1ol y partidas intactas.":"LISTO: juego instalado en espa\xc3\xb1ol."),ciaok?(ingles?FBI_EN:FBI_ES):(ingles?NO_EN:NO_ES),ingles?YA_EN:YA_ES,ingles?AV2:AV1); return e; }
#ifndef _WIN32
static void avance(int m){ static int u=-1; if(m/10!=u){ u=m/10; printf("\r%3d%%",u); fflush(stdout); } }
static void di(const char*f,...){ va_list v; va_start(v,f); printf("\r"); vprintf(f,v); printf("\n"); va_end(v); fflush(stdout); }
int main(int n,char**a){ const char*l=n>2?a[n-1]:""; int k=!strcmp(l,"en")?1:!strcmp(l,"es")?0:-1,m=n-1-(k>=0); if(m==1&&k<0) k=idioma(a[1]); if(m<1||m>2||k<0){ printf("Instalar:   %s ISO CARPETA_DE_LA_SD es|en\nActualizar: %s CARPETA_DE_LA_SD es|en\n",a[0],a[0]); return 2; } ingles=k; return prepara(m==2?a[1]:0,a[m]); }
#else
static HWND V,E[3],Bt,Pr,Tx,Bs[3]; static C R[3][RUTA]; static int consola,corre;
static void avance(int m){ static int u=-1; if(m==u) return; u=m; if(!consola) PostMessageW(Pr,PBM_SETPOS,m,0); }
static void di(const char*f,...){ char b[1600]; C w[1600]; va_list v; va_start(v,f); vsnprintf(b,1600,f,v); va_end(v);
    if(consola){ puts(b); fflush(stdout); return; } MultiByteToWideChar(CP_UTF8,0,b,-1,w,1600); SendMessageW(Tx,WM_SETTEXT,0,(LPARAM)w); }
static DWORD WINAPI hilo(void*x){ SetThreadExecutionState(ES_CONTINUOUS|ES_SYSTEM_REQUIRED); int r=prepara(R[0],R[1]); SetThreadExecutionState(ES_CONTINUOUS); PostMessageW(V,WM_APP,r,0); return 0; }
static HWND Cb; static int eligio;
static void elige(int k){
    if(k==1){ BROWSEINFOW b={0}; b.hwndOwner=V; b.lpszTitle=L"Elige la tarjeta SD de la 3DS (la unidad, no una carpeta de dentro)"; b.ulFlags=BIF_RETURNONLYFSDIRS|BIF_NEWDIALOGSTYLE; PIDLIST_ABSOLUTE i=SHBrowseForFolderW(&b); if(i){ SHGetPathFromIDListW(i,R[1]); CoTaskMemFree(i); size_t n=wcslen(R[1]); if(n&&R[1][n-1]==L'\\') R[1][n-1]=0; } }
    else{ OPENFILENAMEW o={0}; C t[RUTA]=L""; o.lStructSize=sizeof o; o.hwndOwner=V; o.lpstrFile=t; o.nMaxFile=RUTA; o.lpstrFilter=k?L"Persona4Port.3dsx\0*.3dsx\0":L"ISO de PS2\0*.iso\0Todos\0*.*\0"; o.Flags=OFN_FILEMUSTEXIST|OFN_HIDEREADONLY|OFN_NOCHANGEDIR; if(GetOpenFileNameW(&o)) wcscpy(R[k],t); }
    SetWindowTextW(E[k],R[k]);
    if(k==1&&R[1][0]&&instalado(R[1])){ int i=idioma(R[1]); if(i>=0&&!eligio) SendMessageW(Cb,CB_SETCURSEL,i,0); di("El juego ya est\xc3\xa1 en esta SD: se actualiza sin ISO y con tus partidas a salvo. Comprueba el idioma y pulsa el bot\xc3\xb3n."); }
}
static LRESULT CALLBACK pv(HWND h,UINT m,WPARAM w,LPARAM l){
    if(m==WM_COMMAND){ int k=LOWORD(w); if(k==30&&HIWORD(w)==CBN_SELCHANGE) eligio=1; if(k>=10&&k<12&&!corre) elige(k-10);
        if(k==20){ if(corre){ cancela=1; di("Cancelando..."); } else if(!R[1][0]) di("Elige primero la SD."); else if(!R[0][0]&&!instalado(R[1])) di("En esa SD todav\xc3\xad""a no est\xc3\xa1 el juego: elige tambi\xc3\xa9n tu ISO."); else{ corre=1; cancela=0; ingles=SendMessageW(Cb,CB_GETCURSEL,0,0)==1; EnableWindow(Cb,0); for(int i=0;i<2;i++) EnableWindow(Bs[i],0); SetWindowTextW(Bt,L"Cancelar"); CloseHandle(CreateThread(0,0,hilo,0,0,0)); } } return 0; }
    if(m==WM_APP){ corre=0; EnableWindow(Cb,1); for(int i=0;i<2;i++) EnableWindow(Bs[i],1); SetWindowTextW(Bt,L"Instalar o actualizar"); MessageBeep(w?MB_ICONWARNING:MB_OK); return 0; }
    if(m==WM_CLOSE&&corre){ di("Espera a que termine o pulsa Cancelar."); return 0; }
    if(m==WM_DESTROY){ PostQuitMessage(0); return 0; } return DefWindowProcW(h,m,w,l);
}
static HWND mk(const C*c,const C*t,DWORD s,int x,int y,int a,int b,int id){ HWND h=CreateWindowExW(0,c,t,WS_CHILD|WS_VISIBLE|s,x,y,a,b,V,(HMENU)(INT_PTR)id,GetModuleHandleW(0),0); SendMessageW(h,WM_SETFONT,(WPARAM)GetStockObject(DEFAULT_GUI_FONT),0); return h; }
int WINAPI wWinMain(HINSTANCE hi,HINSTANCE q,PWSTR cl,int mo){
    int n; C**a=CommandLineToArgvW(GetCommandLineW(),&n); if(n>=3){ consola=1; ingles=!wcscmp(a[n-1],L"en"); if(!ingles&&wcscmp(a[n-1],L"es")){ di("Falta el idioma al final: es o en"); return 2; } return prepara(n>3?a[1]:0,a[n-2]); }
    CoInitialize(0); INITCOMMONCONTROLSEX ic={sizeof ic,ICC_PROGRESS_CLASS}; InitCommonControlsEx(&ic);
    WNDCLASSW w={0}; w.lpfnWndProc=pv; w.hInstance=hi; w.lpszClassName=L"P4P"; w.hbrBackground=(HBRUSH)(COLOR_BTNFACE+1); w.hCursor=LoadCursorW(0,(LPCWSTR)IDC_ARROW); RegisterClassW(&w);
    RECT r={0,0,560,476}; AdjustWindowRect(&r,WS_OVERLAPPEDWINDOW&~(WS_THICKFRAME|WS_MAXIMIZEBOX),0); V=CreateWindowExW(0,L"P4P",L"Persona 4 para 3DS (beta): preparar la SD",WS_OVERLAPPEDWINDOW&~(WS_THICKFRAME|WS_MAXIMIZEBOX),CW_USEDEFAULT,CW_USEDEFAULT,r.right-r.left,r.bottom-r.top,0,0,hi,0);
    const C*L[2]={L"1. Tu ISO de Persona 4 de PS2, versi\x00f3n americana (para actualizar no hace falta)",L"2. La tarjeta SD de la 3DS"};
    for(int i=0;i<2;i++){ mk(L"STATIC",L[i],0,16,14+54*i,528,18,0); E[i]=mk(L"EDIT",L"",WS_BORDER|ES_READONLY|ES_AUTOHSCROLL,16,33+54*i,430,23,0); Bs[i]=mk(L"BUTTON",L"Elegir...",WS_TABSTOP,454,32+54*i,90,25,10+i); }
    mk(L"STATIC",L"3. Idioma / Language",0,16,122,528,18,0); Cb=mk(L"COMBOBOX",L"",CBS_DROPDOWNLIST|WS_TABSTOP,16,141,200,100,30);
    SendMessageW(Cb,CB_ADDSTRING,0,(LPARAM)L"Espa\x00f1ol"); SendMessageW(Cb,CB_ADDSTRING,0,(LPARAM)L"English"); SendMessageW(Cb,CB_SETCURSEL,0,0);
    Bt=mk(L"BUTTON",L"Instalar o actualizar",WS_TABSTOP|BS_DEFPUSHBUTTON,16,184,528,34,20); Pr=mk(PROGRESS_CLASSW,L"",0,16,228,528,18,0); SendMessageW(Pr,PBM_SETRANGE32,0,1000);
    Tx=mk(L"STATIC",L"Port no oficial hecho con IA (Claude). Este programa no lleva el juego: solo ordena los archivos de tu propia copia. Antes de cambiar nada guarda una copia de tus partidas.\n\nIMPORTANTE: si actualizas el repositorio para actualizar el juego, descarga y ejecuta otra vez el instalador nuevo.\nIMPORTANT: if you update the repo to update the game, download and run the new installer again.\n\n\x00bfYa tienes el icono en el men\x00fa HOME? No hace falta instalar P4.cia otra vez.\nAlready have the icon on the HOME Menu? No need to install P4.cia again.",0,16,256,528,208,0);
    ShowWindow(V,mo); MSG m; while(GetMessageW(&m,0,0,0)>0) if(!IsDialogMessageW(V,&m)){ TranslateMessage(&m); DispatchMessageW(&m); } return 0;
}
#endif
