// camara de mazmorra acorralada: el juego la acerca (de ~620 a ~220) sin cambiar altura ni angulo y solo se ve la cabeza.
// Aqui, solo al dibujar, sube hasta la altura normal, mira hacia abajo y abre un poco la lente segun lo cerca que este.
typedef unsigned int u32;
#define V(a) (*(volatile u32*)(a))
#define F(a) (*(volatile float*)(a))
#define OK(p) ((p)-0x8000000u<0x8000000u)
#define T ((volatile float*)0x98eb00)
extern float*marco(u32);
__attribute__((section(".s.0"),used)) const float*vista(u32 fr){
    const float*M=marco(fr); volatile float*D=T; u32 q=V(0x7d2514),r=V(0x764b70),m; float n,a,d,t,h,l,x,z,c,s,k; int i;
    if(!M||!OK(q)||!OK(r)||V(r+4)!=fr) return M;
    m=V(0x764298); if(!OK(m)) return M; m=V(m+0x38); if(!OK(m)||V(m+4)!=11) return M;
    q=V(q+0x38); if(!OK(q)) return M;
    m=V(q+8); if(m!=6&&m!=0&&m!=5) return M;
    n=F(q+0x28c); d=F(q+0x294); if(!(n>300.f&&n<900.f&&d>-1.f)) return M; if(!(d<n)) return M;
    a=d<MIN?(MIN-d):0.f; d+=a;          // nunca mas cerca que MIN: retrocede lo que falte
    t=(n*.85f-d)/(n*.55f); if(!(t>0.f)) return M; if(t>1.f) t=1.f;
    h=__builtin_sqrtf(M[8]*M[8]+M[10]*M[10]); if(h<.6f) return M;
    x=M[8]/h; z=M[10]/h; s=M[9]; 
    { float H=95.f-s*d+(n-d)*SUBE*t,L=h*d; c=1.f/__builtin_sqrtf(H*H+L*L); k=(L*SB-H*CB)*c; k=s+(k-s)*t; } // seno del angulo que deja su cuerpo entero en la parte baja del cuadro
    c=__builtin_sqrtf(1.f-k*k); l=1.f-ABRE*t;
    for(i=0;i<3;i++) D[i]=M[i]*l;
    D[3]=0; D[4]=-k*x*l; D[5]=c*l; D[6]=-k*z*l; D[7]=0; D[8]=x*c; D[9]=k; D[10]=z*c; D[11]=0;
    D[12]=M[12]-x*a*h; D[13]=M[13]-s*a+(n-d)*SUBE*t; D[14]=M[14]-z*a*h; D[15]=1.f;
    return (const float*)D;
}
