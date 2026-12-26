// wiki.c : wiki.bin (WIK3) a partir de los modelos de los Personas que trae BTL.CVM en la ISO.
// Las laminas con el texto van dentro del programa; las 72 vistas giradas se dibujan aqui.
typedef struct{ uint32_t t; int a,s; } Hijo;
typedef struct{ const uint8_t*d; int n; } Rmd;
static float lf(const uint8_t*p){ float f; memcpy(&f,p,4); return f; }
static int hijo(const uint8_t*d,int*a,int z,Hijo*h){ while(*a+12<=z){ uint32_t t=l4(d+*a),s=l4(d+*a+4); if(t&&!(t&0xffff)){ *a+=2; continue; } if(!t&&!s) return 0; h->t=t; h->a=*a+12; h->s=s; if(s>0x4000000) return 0; *a+=12+s; return 1; } return 0; }
static int hijos(const uint8_t*d,int a,int z,Hijo*h,int m){ int n=0; while(n<m&&hijo(d,&a,z,h+n)) n++; return n; }
static double cf(int h){ int e=h>>11&15,m=h&0x7ff; if(!(h&0x7fff)) return 0; uint32_t v=(uint32_t)(e+112)<<23|m<<12; float f; memcpy(&f,&v,4); return h&0x8000?-(double)f:f; }
static void mul(const double*a,const double*b,double*r){ double q[12]; for(int i=0;i<4;i++) for(int j=0;j<3;j++){ double s=0; for(int k=0;k<3;k++) s+=a[i*3+k]*b[k*3+j]; q[i*3+j]=s+(i==3?b[9+j]:0); } memcpy(r,q,sizeof q); }
static void qm(double*q,const double*t,double*o){ double x=q[0],y=q[1],z=q[2],w=q[3],n=sqrt(x*x+y*y+z*z+w*w); if(!n) n=1; x/=n;y/=n;z/=n;w/=n; double r[12]={1-2*(y*y+z*z),2*(x*y+w*z),2*(x*z-w*y),2*(x*y-w*z),1-2*(x*x+z*z),2*(y*z+w*x),2*(x*z+w*y),2*(y*z-w*x),1-2*(x*x+y*y),t[0],t[1],t[2]}; memcpy(o,r,sizeof r); }
typedef struct{ float p[3],n[3],uv[2]; uint8_t c[4]; } Ver; typedef struct{ int v[3],t; uint8_t c[4]; } Tri; typedef struct{ char n[64]; int w,h,dep,ras,np; const uint8_t*px; uint8_t*d; } Tex;
typedef struct{ Ver*v; Tri*t; Tex x[64]; int nv,nt,nx; } Mod;
static void minus(char*o,const uint8_t*p,int n){ int i=0; for(;i<n&&i<63&&p[i];i++) o[i]=p[i]>='A'&&p[i]<='Z'?p[i]+32:p[i]; o[i]=0; }
static void des8(const uint8_t*I,int w,int h,uint8_t*o){ for(int y=0;y<h;y++){ int sw=((y+2)>>2&1)*4,py=(((y&~3)>>1)+(y&1))&7,c=(y&~15)*w+py*w*2+(y>>1&1); for(int x=0;x<w;x++) o[y*w+x]=I[c+(x&~15)*2+((x+sw)&7)*4+(x>>2&2)]; } }
static void des4(const uint8_t*I,int n,int w,int h,uint8_t*o){ int ph=(w+127)/128,pv=(h+127)/128; for(int y=0;y<h;y++){ int sw=((y+2)>>2&1)*4,py=(((y&~3)>>1)+(y&1))&7,ly=y&127; for(int x=0;x<w;x++){ int pn=(y>>7)*ph+(x>>7),lx=x&127,k=(pn/pv)*32*h*2+(pn%pv)*256+((lx&~31)>>1)*h+(ly&~15)*2+py*h*2+((x+sw)&7)*4+(x>>3&3),c=k<n?I[k]:0; o[y*w+x]=y>>1&1?c>>4:c&15; } } }
static int colores(Tex*t){ int n=t->w*t->h,np=t->np; const uint8_t*px=t->px; if(n<=0||n>4<<20) return 0; t->d=calloc(n,4); uint8_t*ix=0; 
    if(t->dep==32){ const uint8_t*p=np<n*4+80?px+(np>n*4?np-n*4:0):px+80; if(np<n*4) return 0; memcpy(t->d,p,n*4); }
    else{ int hd=t->ras&0x20000?0x50:0,ib=t->dep==8?n:n/2,pal=t->dep==8?256:16; if(hd+ib+hd+pal*4>np) return 0; const uint8_t*I=px+hd,*P=px+hd+ib+hd; ix=malloc(n+2); I64 q=hd?(I64)l4(px+0x20)*l4(px+0x24):0;
        if(t->dep==8){ if(hd&&q*4==n) des8(I,t->w,t->h,ix); else memcpy(ix,I,n); for(int i=0;i<n;i++){ int c=ix[i]; c=(c&~0x18)|(c&8)<<1|(c&16)>>1; memcpy(t->d+4*i,P+4*c,4); } }
        else{ if(hd&&q*8==n) des4(I,ib,t->w,t->h,ix); else for(int i=0;i<n;i++) ix[i]=i&1?I[i/2]>>4:I[i/2]&15; for(int i=0;i<n;i++) memcpy(t->d+4*i,P+4*ix[i],4); } free(ix); }
    for(int i=3;i<4*n;i+=4) t->d[i]=t->d[i]>127?255:t->d[i]*2; return 1; }
#define NF 512
static int modelo(const uint8_t*d,int n,double t,Mod*M){
    static __thread Hijo H[4096],K[1024]; typedef struct{ double m[12]; int p,id; } Fr; Fr*fr=calloc(NF,sizeof(Fr)); double (*loc)[12]=calloc(NF,96),(*W)[12]=calloc(NF,96); uint32_t (*nod)[3]=0; int nn=0,nf=0,cl=-1,an=-1,ok=0; struct{ int a,s; } geo[512]; int ng=0; uint32_t at[512][2]; int na=0;
    int m=hijos(d,0,n,H,4096),k; memset(M,0,sizeof*M);
    for(int i=0;i<m;i++){
        if(H[i].t==0x16){ k=hijos(d,H[i].a,H[i].a+H[i].s,K,1024); for(int j=0;j<k;j++) if(K[j].t==0x15&&M->nx<64){ Hijo h[8],q[4]; int c=hijos(d,K[j].a,K[j].a+K[j].s,h,8),s=0,r=-1; if(c<2) continue; for(int u=0;u<c;u++) if(h[u].t==1&&++s==2) r=u; if(r<0||hijos(d,h[r].a,h[r].a+h[r].s,q,4)<2) continue; Tex x={0}; minus(x.n,d+h[1].a,h[1].s); x.w=l4(d+q[0].a); x.h=l4(d+q[0].a+4); x.dep=l4(d+q[0].a+8); x.ras=l4(d+q[0].a+12); x.px=d+q[1].a; x.np=q[1].s; int e=0; while(e<M->nx&&strcmp(M->x[e].n,x.n)) e++; M->x[e]=x; if(e==M->nx) M->nx++; } }
        else if(H[i].t==0x10&&cl<0) cl=i; else if(H[i].t==0x1b&&an<0) an=i; }
    if(cl<0) goto fin; Hijo A=an>=0?H[an]:(Hijo){0},Cl=H[cl]; int mc=hijos(d,Cl.a,Cl.a+Cl.s,H,4096);
    for(int i=0;i<mc;i++){
        if(H[i].t==0xe){ k=hijos(d,H[i].a,H[i].a+H[i].s,K,1024); nf=l4(d+K[0].a); if(nf>NF) goto fin; for(int j=0;j<nf;j++){ for(int q=0;q<12;q++) fr[j].m[q]=lf(d+K[0].a+4+56*j+4*q); fr[j].p=(int)l4(d+K[0].a+4+56*j+48); fr[j].id=-1; }
            for(int j=1;j<k&&j<=nf;j++){ Hijo h[16]; int c=hijos(d,K[j].a,K[j].a+K[j].s,h,16); for(int q=0;q<c;q++) if(h[q].t==0x11e){ const uint8_t*p=d+h[q].a; fr[j-1].id=l4(p+4); int v=l4(p+8); if(v){ nn=v; nod=malloc(12*v); memcpy(nod,p+20,12*v); } } } }
        else if(H[i].t==0x1a){ k=hijos(d,H[i].a,H[i].a+H[i].s,K,1024); for(int j=0;j<k;j++) if(K[j].t==0xf&&ng<512){ geo[ng].a=K[j].a; geo[ng++].s=K[j].s; } }
        else if(H[i].t==0x14&&na<512){ hijos(d,H[i].a,H[i].a+H[i].s,K,1024); at[na][0]=l4(d+K[0].a); at[na++][1]=l4(d+K[0].a+4); } }
    #define IDX(v) ({ int r_=-1; for(int z_=0;z_<nf;z_++) if(fr[z_].id==(int)(v)) r_=z_; r_; })
    for(int i=0;i<nf;i++) memcpy(loc[i],fr[i].m,96);
    if(nod&&an>=0){ int a=A.a,s=A.s,ver=l4(d+a),typ=l4(d+a+4),nk=l4(d+a+8);
        if(ver==0x100&&typ==2){ int b0=s!=20+nk*22+24?a+44:a+20,oa=b0==a+20?b0+22*nk:s==44+nk*22?a+20:a+20+nk*22; double of[6]; for(int i=0;i<6;i++) of[i]=lf(d+oa+4*i);
            int*pos=malloc(4*nk+4),*ul=malloc(4*nn),*si=malloc(4*nn); for(int i=0;i<nn;i++) ul[i]=si[i]=-1;
            for(int i=0;i<nk;i++){ const uint8_t*q=d+b0+22*i; int c; if(i<nn) c=i; else{ int v=(int)l4(q+18); v=v<0?-1:v/24; if(v<0||v>=i) break; c=pos[v]; } pos[i]=c; if(lf(q)<=t) ul[c]=i; else if(si[c]<0) si[c]=i; }
            for(int c=0;c<nn;c++) if(ul[c]>=0){ int f=IDX(nod[c][0]); if(f<0) continue; double q[2][4],r[2][3]; int e=si[c]>=0?2:1; for(int g=0;g<e;g++){ const uint8_t*p=d+b0+22*(g?si[c]:ul[c]); for(int j=0;j<4;j++) q[g][j]=cf(p[4+2*j]|p[5+2*j]<<8); for(int j=0;j<3;j++) r[g][j]=of[j]+of[3+j]*cf(p[12+2*j]|p[13+2*j]<<8); }
                if(e==2){ double t0=lf(d+b0+22*ul[c]),t1=lf(d+b0+22*si[c]),u=(t-t0)/(t1-t0),z=0; for(int j=0;j<4;j++) z+=q[0][j]*q[1][j]; int sg=z>=0?1:-1; for(int j=0;j<4;j++) q[0][j]=q[0][j]*(1-u)+sg*q[1][j]*u; for(int j=0;j<3;j++) r[0][j]=r[0][j]*(1-u)+r[1][j]*u; }
                qm(q[0],r[0],loc[f]); }
            free(pos); free(ul); free(si); } }
    for(int i=0;i<nf;i++){ if(fr[i].p<0||fr[i].p>=i) memcpy(W[i],loc[i],96); else mul(loc[i],W[fr[i].p],W[i]); }
    for(int z=0;z<na;z++){ int f=at[z][0],g=at[z][1]; if(f>=nf||g>=ng) continue; Hijo h[16]; int c=hijos(d,geo[g].a,geo[g].a+geo[g].s,h,16); if(c<2) continue; int p=h[0].a; uint32_t fl=l4(d+p); int nt=l4(d+p+4),nv=l4(d+p+8); p+=16; if(fl>>24&1) continue; const uint8_t*col=0;
        if(fl&8){ col=d+p; p+=4*nv; int y=0; for(int q=0;q<nv;q++) if(!col[4*q]&&!col[4*q+1]&&!col[4*q+2]) y++; if(y*2>nv) col=0; }
        int ns=fl>>16&255; if(!ns) ns=fl&4?1:0; const uint8_t*uv=ns?d+p:0; p+=8*nv*ns; const uint8_t*tr=d+p; p+=8*nt+16; int hn=l4(d+p+4); p+=8; const uint8_t*V=d+p; p+=12*nv; const uint8_t*Nn=hn?d+p:0;
        k=hijos(d,h[1].a,h[1].a+h[1].s,K,1024); int nm=l4(d+K[0].a); if(nm>256) continue; struct{ const uint8_t*c; int t; } mt[256],m2[256]; int nu=0; for(int q=1;q<k&&q<256;q++){ Hijo y[16],u[4]; int e=hijos(d,K[q].a,K[q].a+K[q].s,y,16); m2[nu].c=d+y[0].a+4; m2[nu].t=-1; for(int r=0;r<e;r++) if(y[r].t==6&&hijos(d,y[r].a,y[r].a+y[r].s,u,4)>=2){ char nm2[64]; minus(nm2,d+u[1].a,u[1].s); m2[nu].t=-1; for(int w=0;w<M->nx;w++) if(!strcmp(M->x[w].n,nm2)) m2[nu].t=w; } nu++; }
        int kk=0,rm[256]; for(int q=0;q<nm;q++){ int v=(int)l4(d+K[0].a+4+4*q); rm[q]=v<0?kk++:v<q?rm[v]:0; if(rm[q]<nu) mt[q].c=m2[rm[q]].c,mt[q].t=m2[rm[q]].t; else mt[q].c=(const uint8_t*)"\xff\xff\xff\xff",mt[q].t=-1; }
        const uint8_t*bi=0,*bw=0; double (*Mh)[12]=0; int nb=0; if(nod) for(int q=0;q<c;q++) if(h[q].t==3){ Hijo y[16]; int e=hijos(d,h[q].a,h[q].a+h[q].s,y,16); for(int r=0;r<e;r++) if(y[r].t==0x116){ int o=y[r].a; nb=d[o]; int nu2=d[o+1]; o+=4+nu2; bi=d+o; o+=4*nv; bw=d+o; o+=16*nv; free(Mh); Mh=calloc(256,96); for(int b=0;b<nb&&b<nn;b++){ double iv[12]; static const uint8_t O[12]={0,1,2,4,5,6,8,9,10,12,13,14}; for(int j=0;j<12;j++) iv[j]=lf(d+o+64*b+4*O[j]); int fi=IDX(nod[b][0]); if(fi>=0) mul(iv,W[fi],Mh[b]); } } }
        M->v=realloc(M->v,(M->nv+nv)*sizeof(Ver)); M->t=realloc(M->t,(M->nt+nt)*sizeof(Tri));
        for(int i=0;i<nv;i++){ double v[3],e[3]={0,0,1},r[3]={0},rn[3]={0}; for(int j=0;j<3;j++){ v[j]=lf(V+12*i+4*j); if(Nn) e[j]=lf(Nn+12*i+4*j); }
            if(Mh){ for(int q=0;q<4;q++){ double w=lf(bw+16*i+4*q); if(w>0){ double*m3=Mh[bi[4*i+q]]; for(int j=0;j<3;j++){ r[j]+=w*(v[0]*m3[j]+v[1]*m3[3+j]+v[2]*m3[6+j]+m3[9+j]); rn[j]+=w*(e[0]*m3[j]+e[1]*m3[3+j]+e[2]*m3[6+j]); } } } }
            else{ double*m3=W[f]; for(int j=0;j<3;j++){ r[j]=v[0]*m3[j]+v[1]*m3[3+j]+v[2]*m3[6+j]+m3[9+j]; rn[j]=e[0]*m3[j]+e[1]*m3[3+j]+e[2]*m3[6+j]; } }
            Ver*o=M->v+M->nv+i; for(int j=0;j<3;j++){ o->p[j]=r[j]; o->n[j]=rn[j]; } o->uv[0]=uv?lf(uv+8*i):0; o->uv[1]=uv?lf(uv+8*i+4):0; if(col) memcpy(o->c,col+4*i,4); else memset(o->c,255,4); }
        int no=0; for(int i=0;i<nt;i++){ const uint8_t*q=tr+8*i; int b1=q[0]|q[1]<<8,a1=q[2]|q[3]<<8,m1=q[4]|q[5]<<8,c1=q[6]|q[7]<<8; if(m1>=nm||a1>=nv||b1>=nv||c1>=nv) continue; Tri*o=M->t+M->nt+no++; o->v[0]=a1+M->nv; o->v[1]=b1+M->nv; o->v[2]=c1+M->nv; o->t=mt[m1].t; memcpy(o->c,mt[m1].c,4); }
        M->nv+=nv; M->nt+=no; free(Mh); }
    ok=M->nt>0; for(int i=0;i<M->nx;i++) if(!colores(&M->x[i])){ free(M->x[i].d); M->x[i].w=M->x[i].h=1; M->x[i].d=malloc(4); memset(M->x[i].d,255,4); }
fin: free(fr); free(loc); free(W); free(nod); return ok;
}
static void suelta(Mod*M){ for(int i=0;i<M->nx;i++) free(M->x[i].d); free(M->v); free(M->t); }
// dibuja N vistas de WxH con supermuestreo 3x (ras.c)
static void vueltas(Mod*M,int W,int H,int N,uint8_t*out){
    enum{SS=3}; int w=W*SS,h=H*SS,nv=M->nv,nt=M->nt; Ver*q=M->v; Tri*t=M->t; Tex*x=M->x; float y0=1e9,y1=-1e9,r=0,x0=1e9,x1=-1e9,z0=1e9,z1=-1e9; char*us=calloc(nv,1); for(int i=0;i<nt;i++) for(int k=0;k<3;k++) us[t[i].v[k]]=1;
    for(int i=0;i<nv;i++) if(us[i]){ float*p=q[i].p; y0=fminf(y0,p[1]);y1=fmaxf(y1,p[1]);x0=fminf(x0,p[0]);x1=fmaxf(x1,p[0]);z0=fminf(z0,p[2]);z1=fmaxf(z1,p[2]); }
    float cx=(x0+x1)/2,cz=(z0+z1)/2; for(int i=0;i<nv;i++) if(us[i]) r=fmaxf(r,hypotf(q[i].p[0]-cx,q[i].p[2]-cz)); free(us);
    float s=fminf(h*.96f/(y1-y0),w*.98f/(2*r)),cy=(y0+y1)/2; float*z=malloc(w*h*4),*o=malloc(w*h*16);
    for(int n=0;n<N;n++,out+=4*W*H){ float an=n*6.2831853f/N,c=cosf(an),sn=sinf(an); for(int i=0;i<w*h;i++) z[i]=-1e9; memset(o,0,w*h*16);
        for(int pa=0;pa<2;pa++) for(int i=0;i<nt;i++){ float P[3][3],L[3]; Ver*u[3]; for(int k=0;k<3;k++){ u[k]=&q[t[i].v[k]]; float X0=u[k]->p[0]-cx,Z0=u[k]->p[2]-cz; P[k][0]=w/2.f+s*(X0*c+Z0*sn); P[k][1]=h/2.f-s*(u[k]->p[1]-cy); P[k][2]=-X0*sn+Z0*c;
                float nx=u[k]->n[0]*c+u[k]->n[2]*sn,nz=-u[k]->n[0]*sn+u[k]->n[2]*c,ny=u[k]->n[1],l=sqrtf(nx*nx+ny*ny+nz*nz)+1e-6f,d=(nx*-.45f+ny*.55f+nz*.70f)/l; d=d*.5f+.5f; L[k]=.62f+.55f*(d<.35f?0:d>.6f?1:(d-.35f)*4); }
            float A=(P[1][0]-P[0][0])*(P[2][1]-P[0][1])-(P[2][0]-P[0][0])*(P[1][1]-P[0][1]); if(!(fabsf(A)>=1e-6f)) continue;
            int xa=fmaxf(0,floorf(fminf(P[0][0],fminf(P[1][0],P[2][0])))),xb=fminf(w-1,ceilf(fmaxf(P[0][0],fmaxf(P[1][0],P[2][0])))),ya=fmaxf(0,floorf(fminf(P[0][1],fminf(P[1][1],P[2][1])))),yb=fminf(h-1,ceilf(fmaxf(P[0][1],fmaxf(P[1][1],P[2][1]))));
            for(int y=ya;y<=yb;y++) for(int xx=xa;xx<=xb;xx++){ float px=xx+.5f,py=y+.5f,b1=((px-P[0][0])*(P[2][1]-P[0][1])-(P[2][0]-P[0][0])*(py-P[0][1]))/A,b2=((P[1][0]-P[0][0])*(py-P[0][1])-(px-P[0][0])*(P[1][1]-P[0][1]))/A,b0=1-b1-b2; if(b0<0||b1<0||b2<0) continue;
                float zz=b0*P[0][2]+b1*P[1][2]+b2*P[2][2]; int j=y*w+xx; if(zz<=z[j]) continue; float C4[4]; for(int k=0;k<4;k++) C4[k]=(b0*u[0]->c[k]+b1*u[1]->c[k]+b2*u[2]->c[k])*t[i].c[k]/255.f;
                if(t[i].t>=0){ Tex*e=&x[t[i].t]; float Uu=b0*u[0]->uv[0]+b1*u[1]->uv[0]+b2*u[2]->uv[0],Q=b0*u[0]->uv[1]+b1*u[1]->uv[1]+b2*u[2]->uv[1]; Uu-=floorf(Uu); Q-=floorf(Q); int tx=(int)(Uu*e->w)%e->w,ty=(int)(Q*e->h)%e->h; uint8_t*p=e->d+4*(ty*e->w+tx); for(int k=0;k<4;k++) C4[k]*=p[k]/255.f; }
                float al=C4[3]/255.f; if(pa==0?al<.9f:al>=.9f||al<.03f) continue; float l=b0*L[0]+b1*L[1]+b2*L[2]; if(!pa) z[j]=zz; if(al>1) al=1; for(int k=0;k<3;k++) o[4*j+k]=o[4*j+k]*(1-al)+fminf(255,C4[k]*l)*al; o[4*j+3]=o[4*j+3]*(1-al)+al; } }
        for(int y=0;y<H;y++) for(int xx=0;xx<W;xx++){ float S[4]={0}; for(int b=0;b<SS*SS;b++) for(int k=0;k<4;k++) S[k]+=o[4*((y*SS+b/SS)*w+xx*SS+b%SS)+k]; uint8_t*p=out+4*(y*W+xx); float al=S[3]/(SS*SS); for(int k=0;k<3;k++) p[k]=al>0.01f?fminf(255,S[k]/(SS*SS)/al):0; p[3]=al*255; } }
    free(z); free(o);
}
// ---- 255 colores por corte mediano, igual que haz_wiki.py
typedef struct{ uint8_t c[3]; int n; } Col; typedef struct{ Col*p; int n,rg,eje; I64 s; } Caja;
static void rango(Caja*b){ b->rg=0; b->eje=0; b->s=0; for(int k=0;k<3;k++){ int a=255,z=0; for(int i=0;i<b->n;i++){ int v=b->p[i].c[k]; if(v<a) a=v; if(v>z) z=v; } if(z-a>b->rg){ b->rg=z-a; b->eje=k; } } for(int i=0;i<b->n;i++) b->s+=b->p[i].n; }
static void ordena(Col*p,int n,int e){ int c[257]={0}; Col*t=malloc(n*sizeof(Col)); for(int i=0;i<n;i++) c[p[i].c[e]+1]++; for(int i=0;i<256;i++) c[i+1]+=c[i]; for(int i=0;i<n;i++) t[c[p[i].c[e]]++]=p[i]; memcpy(p,t,n*sizeof(Col)); free(t); }
#define PW 136
#define PH 176
#define NV 72
#define MW 148
#define MH 182
static int rle(const uint8_t*c,int n,uint8_t*o){ int i=0,k=0; while(i<n){ int j=i; if(!c[i]){ while(j<n&&!c[j]&&j-i<127) j++; if(j==n) break; o[k++]=j-i; } else{ while(j<n&&c[j]&&j-i<128) j++; o[k++]=127+j-i; memcpy(o+k,c+i,j-i); k+=j-i; } i=j; } o[k++]=0; return k; }
typedef struct{ int a,b,d; } Par; static int cpar(const void*x,const void*y){ const Par*a=x,*b=y; return a->d!=b->d?a->d-b->d:a->a!=b->a?a->a-b->a:a->b-b->b; }
static uint8_t*ficha(const uint8_t*rg,const uint8_t*cab,int*tam,int*mayor){ // rg: 72 vistas RGBA -> entrada completa de la wiki
    I64 T=(I64)PW*PH*NV; int*ix=malloc(65536*4); memset(ix,255,65536*4); Col*co=malloc(65536*sizeof(Col)); int nc=0;
    for(I64 k=0;k<T;k++) if(rg[4*k+3]){ const uint8_t*p=rg+4*k; int q=(p[0]>>3)<<11|(p[1]>>2)<<5|p[2]>>3; if(ix[q]<0){ ix[q]=nc; co[nc].c[0]=p[0]&0xf8; co[nc].c[1]=p[1]&0xfc; co[nc].c[2]=p[2]&0xf8; co[nc++].n=0; } co[ix[q]].n++; }
    Caja cs[256]; int n=1; cs[0].p=co; cs[0].n=nc; rango(cs); while(n<255){ int i=0; double me=-1e300; for(int j=0;j<n;j++){ double v=cs[j].n>1?cs[j].rg*pow((double)cs[j].s,.35):-1; if(v>me){ me=v; i=j; } } if(cs[i].n<2) break; Caja b=cs[i]; ordena(b.p,b.n,b.eje); double t=b.s/2.; I64 a=0; int j=0; while(j<b.n-1&&(a<t||!j)) a+=b.p[j++].n; cs[i].n=j; rango(&cs[i]); cs[n].p=b.p+j; cs[n].n=b.n-j; rango(&cs[n]); n++; }
    uint16_t pal[256]={0}; uint8_t*mp=calloc(65536,1); for(int i=0;i<n;i++){ I64 s[3]={0},w=0; for(int j=0;j<cs[i].n;j++){ Col*c=cs[i].p+j; for(int k=0;k<3;k++) s[k]+=(I64)c->c[k]*c->n; w+=c->n; mp[(c->c[0]>>3)<<11|(c->c[1]>>2)<<5|c->c[2]>>3]=i+1; } if(w) pal[i+1]=(s[0]/w>>3)<<11|(s[1]/w>>2)<<5|s[2]/w>>3; }
    // se juntan los dos pares de colores mas parecidos: dejan sitio al reborde blanco y a la sombra
    Par*pr=malloc(256*128*sizeof(Par)); int np=0; for(int a=1;a<256;a++) for(int b=a+1;b<256;b++){ int s=0,A[3]={pal[a]>>11<<3,(pal[a]>>5&63)<<2,(pal[a]&31)<<3},B[3]={pal[b]>>11<<3,(pal[b]>>5&63)<<2,(pal[b]&31)<<3}; for(int k=0;k<3;k++) s+=(A[k]-B[k])*(A[k]-B[k]); pr[np++]=(Par){a,b,s}; } qsort(pr,np,sizeof(Par),cpar);
    uint8_t tb[256],us[256]={0}; int lib[2]={0},nl=0; for(int i=0;i<256;i++) tb[i]=i; for(int i=0;i<np&&nl<2;i++){ int a=pr[i].a,b=pr[i].b; if(us[a]||us[b]) continue; us[a]=us[b]=1; tb[b]=a; lib[nl++]=b; } free(pr); int wh=lib[0],so=lib[1]; pal[wh]=0xffff; pal[so]=0x0841;
    int o=512+66560+512+4*(NV+1); uint8_t*S=malloc(o+NV*MW*(MH*2+2)+4); memcpy(S,cab,512+66560); memcpy(S+512+66560,pal,512); uint32_t of[NV+1]; *mayor=0;
    for(int f=0;f<NV;f++){ static __thread uint8_t g[MW][MH],D[MW][MH],R[MW][MH]; memset(g,0,sizeof g); memset(D,0,sizeof D); memset(R,0,sizeof R); const uint8_t*p=rg+(I64)f*PW*PH*4;
        for(int x=0;x<PW;x++) for(int y=0;y<PH;y++){ const uint8_t*q=p+4*((PH-1-y)*PW+x); if(q[3]) g[x+3][y+4]=tb[mp[(q[0]>>3)<<11|(q[1]>>2)<<5|q[2]>>3]]; }
        static const int8_t V[9][2]={{0,0},{2,0},{-2,0},{0,2},{0,-2},{1,1},{1,-1},{-1,1},{-1,-1}}; for(int x=0;x<MW;x++) for(int y=0;y<MH;y++) if(g[x][y]) for(int k=0;k<9;k++){ int a=x+V[k][1],b=y+V[k][0]; if(a>=0&&a<MW&&b>=0&&b<MH) D[a][b]=1; }
        for(int x=0;x<MW;x++) for(int y=0;y<MH;y++) if(D[x][y]&&x+6<MW&&y>=4) R[x+6][y-4]=so; for(int x=0;x<MW;x++) for(int y=0;y<MH;y++){ if(D[x][y]) R[x][y]=wh; if(g[x][y]) R[x][y]=g[x][y]; }
        of[f]=o; for(int x=0;x<MW;x++) o+=rle(R[x],MH,S+o); if(o-(int)of[f]>*mayor) *mayor=o-of[f]; }
    of[NV]=o; memcpy(S+512+66560+512,of,sizeof of); while(o&3) S[o++]=0; free(ix); free(co); free(mp); *tam=o; return S;
}
// ---- wiki entera. lam: 'n' entradas de 8 bytes (nada, id, arcano, nivel) y luego n laminas de 67072
typedef struct{ const uint8_t*lam; uint8_t*d[16]; int nd[16],base; uint8_t*s[16]; int t[16],m[16]; } Tanda;
static void unapersona(int i,void*x){ Tanda*T=x; int g=T->base+i; const uint8_t*d=T->d[i]; int n=T->nd[i]; T->s[i]=0; if(!d) return; Mod M; int id=T->lam[4+8*g+4]|T->lam[4+8*g+5]<<8; if(id==10){ d+=0x830; n-=0x830; } if(!modelo(d,n,.1,&M)){ suelta(&M); return; } uint8_t*v=malloc((size_t)PW*PH*NV*4); vueltas(&M,PW,PH,NV,v); suelta(&M); uint32_t N=l4(T->lam); T->s[i]=ficha(v,T->lam+4+8*N+67072*g,&T->t[i],&T->m[i]); free(v); }
static int wikibin(FILE*f,int(*busca)(void*,const char*,I64*,I64*),void*u,const uint8_t*lam,const C*tmp,const C*fin,void(*av)(I64)){
    int N=l4(lam),ok=0,mx=0; uint32_t pos=16+8*N; uint8_t*ca=calloc(1,pos); memcpy(ca+16,lam+4,8*N); FILE*g=abre(tmp,"wb"); if(!g||fwrite(ca,1,pos,g)!=pos) goto fin;
    for(int b=0;b<N;b+=8){ Tanda T={lam}; T.base=b; int k=N-b<8?N-b:8,mal=0; for(int i=0;i<k;i++){ char nm[16]; I64 p,n; sprintf(nm,"PS%03X.RMD",lam[4+8*(b+i)+4]|lam[4+8*(b+i)+5]<<8); if(!busca(u,nm,&p,&n)) continue; T.d[i]=calloc(1,n+64); T.nd[i]=n; if(salta(f,p,SEEK_SET)||fread(T.d[i],1,n,f)!=(size_t)n){ free(T.d[i]); T.d[i]=0; } }
        paralelo(unapersona,&T,k); for(int i=0;i<k;i++){ free(T.d[i]); if(!T.s[i]){ mal=1; continue; } uint8_t*e=ca+16+8*(b+i); e[0]=pos;e[1]=pos>>8;e[2]=pos>>16;e[3]=pos>>24; if(fwrite(T.s[i],1,T.t[i],g)!=(size_t)T.t[i]) mal=1; pos+=T.t[i]; if(T.m[i]>mx) mx=T.m[i]; free(T.s[i]); } av(k); if(mal||cancela) goto fin; }
    memcpy(ca,"WIK3",4); uint32_t c[3]={N,mx,NV}; memcpy(ca+4,c,12); if(!salta(g,0,SEEK_SET)&&fwrite(ca,1,16+8*N,g)==(size_t)(16+8*N)) ok=1;
fin: if(g){ if(ok) aldisco(g); if(fclose(g)) ok=0; } if(ok) ok=!mueve(tmp,fin); if(!ok) borra(tmp); free(ca); return ok;
}
