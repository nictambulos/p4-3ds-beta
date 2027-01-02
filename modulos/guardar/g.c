// Guardado en segundo plano. En la PS2 la tarjeta escribia por su cuenta y el juego preguntaba en cada cuadro si habia terminado;
// el port escribia en el acto: con una SD lenta la pantalla se quedaba congelada en "Sobrescribir" y parecia colgado.
// Ahora escribe un hilo aparte y el juego sigue dibujando; mientras escribe, la pregunta responde "todavia no".
typedef unsigned u32;
#define U __attribute__((used,noinline))
typedef struct{ volatile u32 ocupado; u32 a[5]; } G;
#define E ((G*)0x98ecb0)
#define CUADRO (*(volatile u32*)0x940db4)
#define GUA (*(volatile u32*)0x98ec48)
extern int escribe(u32,u32,u32,u32,u32),estado(u32*,u32*);
extern void*hilo(void(*)(void*),void*,u32,int,int,int);
static void trabaja(void*n){
    escribe(E->a[0],E->a[1],E->a[2],E->a[3],E->a[4]);
    __asm__ volatile("mcr p15,0,%0,c7,c10,5"::"r"(0)); E->ocupado=0;
}
U int guarda(u32 a,u32 b,u32 c,u32 d,u32 e){
    G*g=E; if(g->ocupado) return -1;
    g->a[0]=a; g->a[1]=b; g->a[2]=c; g->a[3]=d; g->a[4]=e; GUA=CUADRO+1; g->ocupado=1;
    __asm__ volatile("mcr p15,0,%0,c7,c10,5"::"r"(0));
    if(hilo(trabaja,0,0x8000,0x2f,-2,1)) return 0;
    g->ocupado=0; return escribe(a,b,c,d,e);                                   // sin memoria para el hilo: como antes
}
U int pregunta(u32*op,u32*res){
    if(E->ocupado){ GUA=CUADRO+1; return 0; }                                  // GUA: cerrar el juego espera a que acabe
    return estado(op,res);
}
