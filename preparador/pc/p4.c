// Persona 4 (PS2) -> 3DS: prepara la SD a partir de tu propia ISO. No incluye ni descarga nada del juego.
// Hecho por Claude (IA de Anthropic). Windows: ventana, o "P4Preparar.exe ISO SD [3DSX]". Linux/Mac: ./p4preparar ISO SD [3DSX]
#define _FILE_OFFSET_BITS 64
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <stdarg.h>
#include <errno.h>
static void di(const char*f,...);
static int english;
static void idioma(void){ const char *v=getenv("P4_LANGUAGE"); english=v&&(!strcmp(v,"en")||!strcmp(v,"EN")); }
static const char*tr(const char*s){
 static const struct {const char*es,*en;} t[]={
{"ERROR: no puedo crear %s (Windows %lu). Comprueba permisos y bloqueo de escritura.","ERROR: cannot create %s (Windows %lu). Check permissions and the write lock."},
{"ERROR: no puedo crear %s (%s). Comprueba permisos y bloqueo de escritura.","ERROR: cannot create %s (%s). Check permissions and the write lock."},
{"Copiando %s...","Copying %s..."},
{"ERROR: no puedo escribir en esa carpeta. ¿La SD está bloqueada?","ERROR: cannot write to this folder. Is the SD locked?"},
{"ERROR: la ISO está cortada o dañada (se acabó en %s).","ERROR: the ISO is truncated or damaged (stopped at %s)."},
{"ERROR: fallo al escribir %s. ¿SD llena o dañada?","ERROR: failed to write %s. Is the SD full or damaged?"},
{"ERROR: fallo al escribir %s.","ERROR: failed to write %s."},
{"Comprobando %s...","Verifying %s..."},
{"ERROR: %s no quedó bien grabado. Prueba otra vez o con otra SD.","ERROR: %s did not verify. Try again or use another SD."},
{"ERROR: no pude poner el nombre final a %s.","ERROR: could not rename %s."},
{"Abriendo la ISO...","Opening ISO..."},
{"ERROR: no puedo abrir la ISO.","ERROR: cannot open the ISO."},
{"ERROR: ese archivo no es una ISO válida. Si es .bin, .cso, .chd, .zip o .7z, conviértelo o descomprímelo a .iso primero.","ERROR: not a valid ISO. Convert or extract .bin, .cso, .chd, .zip or .7z to .iso first."},
{"ERROR: esta ISO no es Persona 4 de PS2 americano (SLUS-21782). Con otra versión el port no funciona.","ERROR: this is not the US PS2 version of Persona 4 (SLUS-21782). Other versions are unsupported."},
{"ERROR: en la ISO falta %s.","ERROR: the ISO is missing %s."},
{"ERROR: la ISO está cortada: %s no está entero.","ERROR: the ISO is truncated: %s is incomplete."},
{"ERROR: %s está dañado en la ISO.","ERROR: %s is damaged in the ISO."},
{"ERROR: la ruta elegida es demasiado larga.","ERROR: the selected path is too long."},
{"ERROR: la ruta elegida no es una carpeta disponible. Elige la unidad de la SD o su carpeta 3ds.","ERROR: select the SD root or its 3ds folder."},
{"ERROR: ruta demasiado larga.","ERROR: path too long."},
{"ERROR: no hay sitio en la SD: hacen falta %d MB y quedan %d MB.","ERROR: the SD needs %d MB but has %d MB free."},
{"%s ya estaba en la SD.","%s is already on the SD."},
{"Cancelado. Puedes volver a empezar cuando quieras.","Cancelled. You can start again at any time."},
{"Aviso: algún archivo no mide lo mismo que el mío; puede que tu ISO esté modificada.","Warning: a file differs from the expected size. The ISO may be modified."},
{"LISTO: todo está en su sitio. Expulsa la SD con seguridad y abre Persona4Port en la 3DS.","DONE: files are ready. Safely eject the SD and open Persona4Port on your 3DS."},
{"Los datos del juego están listos, pero ese Persona4Port.3dsx no es el que usa este programa (o no se pudo grabar). No lo he tocado.","The game data is ready, but this Persona4Port.3dsx is unsupported or could not be written. It was not changed."},
{"Los datos del juego están listos. FALTA el programa Persona4Port.3dsx: no sale de la ISO y no se puede incluir aquí. Sin él no se puede jugar.","The game data is ready. Persona4Port.3dsx is missing. It cannot be extracted from the ISO."},
{"Cancelando...","Cancelling..."},
{"Elige primero la ISO y la SD.","Choose the ISO and SD first."},
{"Espera a que termine o pulsa Cancelar.","Wait for completion or press Cancel."},
{"ERROR: la SD está protegida contra escritura (Windows 19). Revisa el interruptor LOCK del adaptador o prueba otro lector.","ERROR: the SD is write-protected (Windows 19). Check the adapter's LOCK switch or try another reader."},
}; if(english) for(size_t i=0;i<sizeof t/sizeof *t;i++) if(!strcmp(s,t[i].es)) return t[i].en; return s; }

#include "parche.h"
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
#define junta(d,n,a,b) _snwprintf(d,n,L"%ls%ls%ls",a,((a)[0]&&((a)[wcslen(a)-1]==L'\\'||(a)[wcslen(a)-1]==L'/'))?L"":L"\\",b)
#define borra(p) DeleteFileW(p)
#define crea(p) (!CreateDirectoryW(p,0))
static int mueve(const C*a,const C*b){ return MoveFileExW(a,b,MOVEFILE_REPLACE_EXISTING|MOVEFILE_WRITE_THROUGH)?0:-1; }
static int existe(const C*p){ return GetFileAttributesW(p)!=INVALID_FILE_ATTRIBUTES; }
static int directorio(const C*p){ DWORD a=GetFileAttributesW(p); return a!=INVALID_FILE_ATTRIBUTES && (a&FILE_ATTRIBUTE_DIRECTORY); }
static int igual3ds(const C*p){ return !_wcsicmp(p,L"3ds"); }
static void fallo_carpeta(const C*p,DWORD e){
    if(e==ERROR_WRITE_PROTECT){di("ERROR: la SD está protegida contra escritura (Windows 19). Revisa el interruptor LOCK del adaptador o prueba otro lector.");return;}
    char ruta[4096]={0}; WideCharToMultiByte(CP_UTF8,0,p,-1,ruta,sizeof ruta,0,0);
    di("ERROR: no puedo crear %s (Windows %lu). Comprueba permisos y bloqueo de escritura.",ruta,(unsigned long)e);
}
static I64 libre(const C*p){ ULARGE_INTEGER u; return GetDiskFreeSpaceExW(p,&u,0,0)?(I64)u.QuadPart:-1; }
static void aldisco(FILE*f){ fflush(f); FlushFileBuffers((HANDLE)_get_osfhandle(_fileno(f))); }

#else
#include <sys/stat.h>
#include <strings.h>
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
static int directorio(const C*p){ struct stat st; return !stat(p,&st) && S_ISDIR(st.st_mode); }
static int igual3ds(const C*p){ return !strcasecmp(p,"3ds"); }
static void fallo_carpeta(const C*p,int e){ di("ERROR: no puedo crear %s (%s). Comprueba permisos y bloqueo de escritura.",p,strerror(e)); }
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
static void paso(I64 n){ hecho+=n; avance(total?(int)(hecho*990/total):0); }
// Compare an existing CVM with its ISO bytes before skipping it.
static int coincide(FILE*f,I64 pos,I64 n,const C*path){
    FILE*g=abre(path,"rb"); if(!g) return 0;
    uint8_t *otro=malloc(TR); if(!otro){fclose(g);return 0;}
    int ok=!salta(f,pos,SEEK_SET); I64 q=n;
    while(ok&&q&&!cancela){size_t k=q>TR?TR:(size_t)q;
        if(fread(bu,1,k,f)!=k||fread(otro,1,k,g)!=k||memcmp(bu,otro,k)) ok=0;
        else {q-=k;paso(2*k);}
    }
    free(otro);fclose(g);return ok&&!q&&!cancela;
}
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
static int programa(const C*src,const C*car){
    C en[RUTA]; junta(en,RUTA,car,T("Persona4Port.3dsx")); uint32_t n=0; const C*p=src&&src[0]?src:en; uint8_t*b=lee(p,&n); if(!b) return src&&src[0]?-1:0;
    uint32_t c=crc(0,b,n); int r=-1;
    C bak[RUTA]; junta(bak,RUTA,car,T("Persona4Port_original.bak"));
    if(p==en&&!(n==FIN_N&&c==FIN_C)&&!(n==BASE_N&&c==BASE_C)){ uint32_t m=0; uint8_t*o=lee(bak,&m); if(o&&m==BASE_N&&crc(0,o,m)==BASE_C){ free(b); b=o; n=m; c=BASE_C; p=bak; } else free(o); }  // hay una version anterior: se parte de la copia original
    if(n==FIN_N&&(c==FIN_C||c==0x440b6e11u)) r=p==en||graba(car,T("Persona4Port.3dsx"),T("Persona4Port.tmp"),b,n)?1:-1;
    else if(n==BASE_N&&c==BASE_C){
        uint8_t*z=malloc(FIN_N); uint32_t k=0,o=0;
        while(z&&k<sizeof parche){ if(!parche[k]){ uint32_t q=l4(parche+k+1),m=l4(parche+k+5); memcpy(z+o,b+q,m); o+=m; k+=9; } else{ uint32_t m=l4(parche+k+1); memcpy(z+o,parche+k+5,m); o+=m; k+=5+m; } }
        if(z&&o==FIN_N&&crc(0,z,o)==FIN_C&&(p!=en||graba(car,T("Persona4Port_original.bak"),T("Persona4Port.tmp"),b,n))&&graba(car,T("Persona4Port.3dsx"),T("Persona4Port.tmp"),z,o)) r=1; free(z);
    }
    free(b); return r;
}
// Acepta la raiz de la SD o su carpeta 3ds, incluso con separador final.
static int es_3ds(const C*sd){
    size_t n=0; while(sd[n]) n++;
    while(n && (sd[n-1]=='/' || sd[n-1]=='\\')) n--;
    size_t a=n; while(a && sd[a-1]!='/' && sd[a-1]!='\\') a--;
    if(n-a!=3) return 0;
    C nombre[4]={sd[a],sd[a+1],sd[a+2],0}; return igual3ds(nombre);
}
static int asegura(const C*p){
    if(directorio(p)) return 1;
    if(!crea(p)) return 1;
#ifdef _WIN32
    DWORD e=GetLastError();
#else
    int e=errno;
#endif
    if(directorio(p)) return 1;
    fallo_carpeta(p,e); return 0;
}
// 0 = todo listo; 1 = datos listos, falta el programa; 2 = error
static int prepara(const C*iso,const C*sd,const C*prog){
    uint8_t s[2048]; hecho=total=0; idtam=0; for(int i=0;i<4;i++) A[i].pos=A[i].tam=0; if(!bu) bu=malloc(TR); if(!bu){di("ERROR: no puedo escribir en esa carpeta. \xc2\xbfLa SD est\xc3\xa1 bloqueada?");return 2;}
    di("Abriendo la ISO..."); FILE*f=abre(iso,"rb"); if(!f){ di("ERROR: no puedo abrir la ISO."); return 2; }
    if(salta(f,16*2048,SEEK_SET)||fread(s,1,2048,f)!=2048||memcmp(s+1,"CD001",5)){ di("ERROR: ese archivo no es una ISO v\xc3\xa1lida. Si es .bin, .cso, .chd, .zip o .7z, convi\xc3\xa9rtelo o descompr\xc3\xadmelo a .iso primero."); fclose(f); return 2; }
    carpeta(f,l4(s+158),l4(s+166),0);
    char id[2049]={0}; if(idtam&&idtam<=2048&&!salta(f,idpos,SEEK_SET)&&fread(id,1,idtam,f)!=idtam) id[0]=0;
    if(!strstr(id,"SLUS_217.82")){ di("ERROR: esta ISO no es Persona 4 de PS2 americano (SLUS-21782). Con otra versi\xc3\xb3n el port no funciona."); fclose(f); return 2; }
    salta(f,0,SEEK_END); I64 fin=donde(f),falta=0; C car[RUTA],p[RUTA]; int raro=0;
    for(int i=0;i<4;i++){
        if(!A[i].tam){ di("ERROR: en la ISO falta %s.",A[i].n); fclose(f); return 2; }
        if(A[i].pos+A[i].tam>fin){ di("ERROR: la ISO est\xc3\xa1 cortada: %s no est\xc3\xa1 entero.",A[i].n); fclose(f); return 2; }
        if(salta(f,A[i].pos,SEEK_SET)||fread(s,1,16,f)!=16||memcmp(s,"CVMH",4)){ di("ERROR: %s est\xc3\xa1 da\xc3\xb1""ado en la ISO.",A[i].n); fclose(f); return 2; }
        if(A[i].tam!=A[i].bien) raro=1;
    }
    size_t longitud=0; while(sd[longitud]) longitud++;
    if(longitud>RUTA-64){ di("ERROR: la ruta elegida es demasiado larga."); fclose(f); return 2; }
    if(!directorio(sd)){ di("ERROR: la ruta elegida no es una carpeta disponible. Elige la unidad de la SD o su carpeta 3ds."); fclose(f); return 2; }
    if(es_3ds(sd)){
        size_t n=0; while(sd[n]) n++;
        if(n>=RUTA){ di("ERROR: ruta demasiado larga."); fclose(f); return 2; }
        memcpy(p,sd,(n+1)*sizeof(C));
    } else { junta(p,RUTA,sd,T("3ds")); }
    if(!asegura(p)){ fclose(f); return 2; }
    junta(car,RUTA,p,T("Persona4Port")); if(!asegura(car)){ fclose(f); return 2; }
    int pone[4];
    for(int i=0;i<4;i++) total+=2*A[i].tam;
    for(int i=0;i<4;i++){
        junta(p,RUTA,car,A[i].w); I64 t=mide(p);
        pone[i]=t!=A[i].tam;
        if(!pone[i]){
            di("Comprobando %s...",A[i].n);
            if(!coincide(f,A[i].pos,A[i].tam,p)){pone[i]=1;total+=2*A[i].tam;}
        }
        if(cancela){fclose(f);di("Cancelado. Puedes volver a empezar cuando quieras.");return 2;}
        if(pone[i]) falta+=A[i].tam;
    }
    I64 l=libre(car); if(l>=0&&l<falta+(16<<20)){ di("ERROR: no hay sitio en la SD: hacen falta %d MB y quedan %d MB.",(int)(falta>>20)+16,(int)(l>>20)); fclose(f); return 2; }
    for(int i=0;i<4;i++){ if(!pone[i]){ di("%s ya estaba en la SD.",A[i].n); continue; } if(!copia(f,A[i].pos,A[i].tam,car,A[i].w,A[i].n)){ fclose(f); if(cancela) di("Cancelado. Puedes volver a empezar cuando quieras."); return 2; } }
    fclose(f); if(raro) di("Aviso: alg\xc3\xban archivo no mide lo mismo que el m\xc3\xado; puede que tu ISO est\xc3\xa9 modificada.");
    int r=programa(prog,car); if(r==1) avance(1000);
    if(r==1){ di("LISTO: todo est\xc3\xa1 en su sitio. Expulsa la SD con seguridad y abre Persona4Port en la 3DS."); return 0; }
    if(r<0) di("Los datos del juego est\xc3\xa1n listos, pero ese Persona4Port.3dsx no es el que usa este programa (o no se pudo grabar). No lo he tocado.");
    else di("Los datos del juego est\xc3\xa1n listos. FALTA el programa Persona4Port.3dsx: no sale de la ISO y no se puede incluir aqu\xc3\xad. Sin \xc3\xa9l no se puede jugar.");
    return 1;
}
#ifndef _WIN32
static void avance(int m){ static int u=-1; if(m/10!=u){ u=m/10; printf("\r%3d%%",u); fflush(stdout); } }
static void di(const char*f,...){ f=tr(f); va_list v; va_start(v,f); printf("\r"); vprintf(f,v); printf("\n"); va_end(v); fflush(stdout); }
int main(int n,char**a){ idioma(); if(n<3){ printf("Uso: %s ISO CARPETA_DE_LA_SD [Persona4Port.3dsx]\n",a[0]); return 2; } return prepara(a[1],a[2],n>3?a[3]:0); }
#else
static HWND V,E[3],Bt,Pr,Tx,Bs[3],Ls[3],Lang; static C R[3][RUTA]; static int consola,corre;
static void avance(int m){ static int u=-1; if(m==u) return; u=m; if(!consola) PostMessageW(Pr,PBM_SETPOS,m,0); }
static void di(const char*f,...){ f=tr(f); char b[700]; C w[700]; va_list v; va_start(v,f); vsnprintf(b,700,f,v); va_end(v);
    if(consola){ puts(b); fflush(stdout); return; } MultiByteToWideChar(CP_UTF8,0,b,-1,w,700); SendMessageW(Tx,WM_SETTEXT,0,(LPARAM)w); }
static DWORD WINAPI hilo(void*x){ SetThreadExecutionState(ES_CONTINUOUS|ES_SYSTEM_REQUIRED); int r=prepara(R[0],R[1],R[2]); SetThreadExecutionState(ES_CONTINUOUS); PostMessageW(V,WM_APP,r,0); return 0; }
static void elige(int k){
    if(k==1){ BROWSEINFOW b={0}; b.hwndOwner=V; b.lpszTitle=english?L"Choose the SD root or its 3ds folder":L"Elige la unidad de la SD o su carpeta 3ds"; b.ulFlags=BIF_RETURNONLYFSDIRS|BIF_NEWDIALOGSTYLE; PIDLIST_ABSOLUTE i=SHBrowseForFolderW(&b); if(i){ C t[RUTA]=L""; if(SHGetPathFromIDListW(i,t)) wcscpy(R[1],t); CoTaskMemFree(i); /* Mantener F:\\ como raiz absoluta. */ } }
    else{ OPENFILENAMEW o={0}; C t[RUTA]=L""; o.lStructSize=sizeof o; o.hwndOwner=V; o.lpstrFile=t; o.nMaxFile=RUTA; o.lpstrFilter=k?L"Persona4Port.3dsx\0*.3dsx\0":L"ISO de PS2\0*.iso\0Todos\0*.*\0"; o.Flags=OFN_FILEMUSTEXIST|OFN_HIDEREADONLY|OFN_NOCHANGEDIR; if(GetOpenFileNameW(&o)) wcscpy(R[k],t); }
    SetWindowTextW(E[k],R[k]);
}
static void etiquetas(void){
 const C*es[]={L"1. Tu ISO de Persona 4 de PS2, versi\x00f3n americana (SLUS-21782)",L"2. La tarjeta SD de la 3DS",L"3. Tu Persona4Port.3dsx (si ya est\x00e1 en la SD, d\x00e9jalo vac\x00edo)"};
 const C*en[]={L"1. Your US Persona 4 PS2 ISO (SLUS-21782)",L"2. Your 3DS SD card or its 3ds folder",L"3. Your Persona4Port.3dsx (leave empty if already on the SD)"};
 for(int i=0;i<3;i++){SetWindowTextW(Ls[i],english?en[i]:es[i]);SetWindowTextW(Bs[i],english?L"Browse...":L"Elegir...");}
 SetWindowTextW(Bt,english?L"Prepare SD":L"Preparar la SD");
 SetWindowTextW(Lang,english?L"Espa\x00f1ol":L"English");
 SetWindowTextW(Tx,english?L"Unofficial port. Uses files from your own copy. Saves are untouched.":L"Port no oficial. Usa los archivos de tu copia. No toca tus partidas.");
}
static LRESULT CALLBACK pv(HWND h,UINT m,WPARAM w,LPARAM l){
    if(m==WM_COMMAND){ int k=LOWORD(w); if(k==21&&!corre){english=!english; etiquetas(); return 0;} if(k>=10&&k<13&&!corre) elige(k-10);
        if(k==20){ if(corre){ cancela=1; di("Cancelando..."); } else if(!R[0][0]||!R[1][0]) di("Elige primero la ISO y la SD."); else{ corre=1; cancela=0; for(int i=0;i<3;i++) EnableWindow(Bs[i],0); SetWindowTextW(Bt,english?L"Cancel":L"Cancelar"); EnableWindow(Lang,0); CloseHandle(CreateThread(0,0,hilo,0,0,0)); } } return 0; }
    if(m==WM_APP){
        corre=0; for(int i=0;i<3;i++) EnableWindow(Bs[i],1); EnableWindow(Lang,1);
        SetWindowTextW(Bt,english?L"Prepare SD":L"Preparar la SD");
        // Keep the last diagnostic in Tx. The language labels must not reset it.
        if(w==0) MessageBoxW(V,english?L"SD preparation completed successfully. Safely eject the SD before removing it.":L"La SD se prepar\x00f3 correctamente. Exp\x00falsala de forma segura antes de retirarla.",english?L"Preparation complete":L"Preparaci\x00f3n completada",MB_OK|MB_ICONINFORMATION);
        else if(cancela) MessageBoxW(V,english?L"Preparation was cancelled.":L"La preparaci\x00f3n se cancel\x00f3.",english?L"Cancelled":L"Cancelado",MB_OK|MB_ICONWARNING);
        else MessageBoxW(V,english?L"Preparation did not finish successfully. Check the message in the window.":L"La preparaci\x00f3n no termin\x00f3 correctamente. Revisa el mensaje de la ventana.",english?L"Check preparation":L"Revisar preparaci\x00f3n",MB_OK|MB_ICONWARNING);
        return 0;
    }
    if(m==WM_CLOSE&&corre){ di("Espera a que termine o pulsa Cancelar."); return 0; }
    if(m==WM_DESTROY){ PostQuitMessage(0); return 0; } return DefWindowProcW(h,m,w,l);
}
static HWND mk(const C*c,const C*t,DWORD s,int x,int y,int a,int b,int id){ HWND h=CreateWindowExW(0,c,t,WS_CHILD|WS_VISIBLE|s,x,y,a,b,V,(HMENU)(INT_PTR)id,GetModuleHandleW(0),0); SendMessageW(h,WM_SETFONT,(WPARAM)GetStockObject(DEFAULT_GUI_FONT),0); return h; }
int WINAPI wWinMain(HINSTANCE hi,HINSTANCE q,PWSTR cl,int mo){
    idioma(); int n; C**a=CommandLineToArgvW(GetCommandLineW(),&n); if(n>=3){ consola=1; return prepara(a[1],a[2],n>3?a[3]:0); }
    CoInitialize(0); INITCOMMONCONTROLSEX ic={sizeof ic,ICC_PROGRESS_CLASS}; InitCommonControlsEx(&ic);
    WNDCLASSW w={0}; w.lpfnWndProc=pv; w.hInstance=hi; w.lpszClassName=L"P4P"; w.hbrBackground=(HBRUSH)(COLOR_BTNFACE+1); w.hCursor=LoadCursorW(0,(LPCWSTR)IDC_ARROW); RegisterClassW(&w);
    RECT r={0,0,560,330}; AdjustWindowRect(&r,WS_OVERLAPPEDWINDOW&~(WS_THICKFRAME|WS_MAXIMIZEBOX),0); V=CreateWindowExW(0,L"P4P",L"Persona 4 para 3DS (beta): preparar la SD",WS_OVERLAPPEDWINDOW&~(WS_THICKFRAME|WS_MAXIMIZEBOX),CW_USEDEFAULT,CW_USEDEFAULT,r.right-r.left,r.bottom-r.top,0,0,hi,0);
    const C*L[3]={L"1. Tu ISO de Persona 4 de PS2, versi\x00f3n americana (SLUS-21782)",L"2. La tarjeta SD de la 3DS",L"3. Tu Persona4Port.3dsx original (si ya est\x00e1 en la SD, d\x00e9jalo vac\x00edo)"};
    for(int i=0;i<3;i++){ Ls[i]=mk(L"STATIC",L[i],0,16,14+54*i,528,18,0); E[i]=mk(L"EDIT",L"",WS_BORDER|ES_READONLY|ES_AUTOHSCROLL,16,33+54*i,430,23,0); Bs[i]=mk(L"BUTTON",L"Elegir...",WS_TABSTOP,454,32+54*i,90,25,10+i); }
    Bt=mk(L"BUTTON",L"Preparar la SD",WS_TABSTOP|BS_DEFPUSHBUTTON,16,184,528,34,20); Pr=mk(PROGRESS_CLASSW,L"",0,16,228,528,18,0); SendMessageW(Pr,PBM_SETRANGE32,0,1000);
    Tx=mk(L"STATIC",L"Port no oficial hecho con IA (Claude). Este programa no lleva el juego: solo ordena los archivos de tu propia copia. Tus partidas no se tocan.",0,16,256,365,64,0);
    Lang=mk(L"BUTTON",L"English",WS_TABSTOP,400,258,144,28,21); etiquetas();
    ShowWindow(V,mo); MSG m; while(GetMessageW(&m,0,0,0)>0) if(!IsDialogMessageW(V,&m)){ TranslateMessage(&m); DispatchMessageW(&m); } return 0;
}
#endif
