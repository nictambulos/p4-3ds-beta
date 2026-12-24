// boton circular -> palanca de la PS2: zona muerta redonda y tope al alcance de cualquier 3DS (los usados no pasan de ~140 de 156, y menos en diagonal)
typedef unsigned char u8;
__attribute__((section(".s.0"),used)) void palanca(const short*c,u8*o){
    float x=c[0],y=-c[1],m=x*x+y*y,k; int a,b;
    if(m<NADA*NADA){ o[6]=o[7]=0x80; return; }
    m=__builtin_sqrtf(m); k=(m-NADA)*(127.f/(TOPE-NADA)); if(k>127.f) k=127.f; k/=m;
    a=128+(int)(x*k); b=128+(int)(y*k);
    o[6]=a<0?0:a>255?255:a; o[7]=b<0?0:b>255?255:b;
}
