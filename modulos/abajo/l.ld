texto = 0x1089f4; ancho = 0x108988; caja = 0x108c6c; sprintf_ = 0x4a637c; memcmp_ = 0x499d70; pronos = 0x3141c8; arcano = 0x1905f0; fin_dibujo = 0x10a48c;
SECTIONS{ .B 0x283e80:{*(.b) *(.b.r)} ASSERT(SIZEOF(.B)<=1920,"B")
 .A 0x2b5e90:{*(.a) *(.a.r) *(.rodata* .text*)} ASSERT(SIZEOF(.A)<=2288,"A")
 .C 0x31c4cc:{*(.c) *(.c.r1) *(.c.r)} ASSERT(SIZEOF(.C)<=1436,"C") 
 /DISCARD/ : {*(.ARM.*) *(.comment)} }
