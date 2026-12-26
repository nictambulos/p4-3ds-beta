// guion.c E2 SALIDA CVM... : e2.bin como parche: trozos que se copian de los CVM de la ISO + bytes traducidos
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stdint.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <fcntl.h>
typedef uint8_t u8; typedef uint32_t u32; enum{K=16,HB=24};
static u32 hs(const u8*p){ uint64_t a,b; memcpy(&a,p,8); memcpy(&b,p+8,8); return (a*0x9E3779B97F4A7C15ull^b*0xC2B2AE3D27D4EB4Full)*0xff51afd7ed558ccdull>>(64-HB); }
int main(int n,char**a){ struct stat s; int f=open(a[1],O_RDONLY); fstat(f,&s); u32 N=s.st_size; u8*e=mmap(0,N,PROT_READ,MAP_PRIVATE,f,0); int*h=malloc(4<<HB),*nx=malloc(4*N); memset(h,255,4<<HB);
 u32*bl=calloc(N,4),*bp=calloc(N,4); u8*bc=calloc(N,1); for(u32 i=0;i+K<=N;i++){ int z=1; for(int k=1;k<K;k++) if(e[i+k]!=e[i]) z=0; if(z){ continue; } u32 q=hs(e+i); nx[i]=h[q]; h[q]=i; }
 for(int c=3;c<n;c++){ f=open(a[c],O_RDONLY); fstat(f,&s); size_t M=s.st_size; u8*d=mmap(0,M,PROT_READ,MAP_PRIVATE,f,0); madvise(d,M,MADV_SEQUENTIAL);
  for(size_t p=0;p+K<=M;p+=K){ int t=0; for(int i=h[hs(d+p)];i>=0&&t<24;i=nx[i],t++){ if(memcmp(e+i,d+p,K)) continue; if(bl[i]>K) { if(bp[i]*1ull==p&&bc[i]==c-3) continue; }
    u32 x=0; while(x<(u32)i&&x<p&&e[i-x-1]==d[p-x-1]&&x<4096) x++; u32 l=K; while(i+l<N&&p+l<M&&e[i+l]==d[p+l]) l++;
    u32 st=i-x,L=l+x; if(L>bl[st]){ for(u32 k=0;k<L&&st+k<N;k++){ if(L-k>bl[st+k]){ bl[st+k]=L-k; bp[st+k]=p-x+k; bc[st+k]=c-3; } else if(k>64&&bl[st+k]>=L-k) break; } } } } munmap(d,M); }
 FILE*g=fopen(a[2],"wb"); u32 i=0,lit=0,ops=0; fwrite(&N,4,1,g); while(i<N){ u32 j=i; while(j<N&&bl[j]<K) j++; u32 m=j-i,L=j<N?bl[j]:0,o=j<N?bp[j]:0; u32 w[3]={m,L|(u32)(j<N?bc[j]:0)<<28,o}; fwrite(w,4,3,g); fwrite(e+i,1,m,g); lit+=m; ops++; i=j+L; } fclose(g); printf("total %u literal %u ops %u\n",N,lit,ops); }
