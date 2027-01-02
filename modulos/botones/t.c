// Botones de 3DS en los dibujos del juego: antes de subir una imagen se mira si es una de las hojas con botones de PS2 y se aplican las diferencias de b.bin
// (hecho por herramientas/haz_botones.py). Si la imagen no es exactamente la esperada no se toca; una ya cambiada tampoco coincide.
typedef unsigned char u8; typedef unsigned short u16; typedef unsigned int u32;
typedef struct{ u16 w,h; u8 bpp,n; u16 _; }Hoja; typedef struct{ u32 suma; u16 x,y,ancho,alto; }Zona;   // ancho en bytes
extern const u8 BOT[];
__attribute__((used)) void cambia(int*t){
  const int*c=(const int*)t[0]; u8*pix=(u8*)t[1]; const u8*p=BOT; u32 w,h,b;
  if(!c||!pix) return; w=c[3]; h=c[4]; b=c[5]; if(b!=4&&b!=8) return;
  for(;;){ const Hoja*o=(const Hoja*)p; if(!o->w) return; p+=8;
    for(int k=0;k<o->n;k++){ const Zona*z=(const Zona*)p; u32 n=z->ancho*z->alto; p+=12;
      if(o->w==w&&o->h==h&&o->bpp==b){ u8*q=pix+z->y*c[6]+(b==4?z->x>>1:z->x); u32 s=2166136261u; int x,y;
        for(y=0;y<z->alto;y++) for(x=0;x<z->ancho;x++) s=(s^q[y*c[6]+x])*16777619u;
        if(s==z->suma) for(y=0;y<z->alto;y++) for(x=0;x<z->ancho;x++) q[y*c[6]+x]^=p[y*z->ancho+x]; }
      p+=(n+3)&~3u; } }
}
