a_lista = 0x26913c; corre = 0x2b7b70; luz = 0x2b3f6c; matriz_o = 0x281df0; uniforme_o = 0x1015ec;
SECTIONS{
.A 0x1a4cdc:{*(.a)} ASSERT(SIZEOF(.A)<=428,"A")
.B 0x20b0e8:{*(.b)} ASSERT(SIZEOF(.B)<=412,"B")
.C 0x21ecec:{*(.c)} ASSERT(SIZEOF(.C)<=392,"C")
.S 0x2b5a10:{*(.s) *(.rodata* .text*)} ASSERT(SIZEOF(.S)<=972,"S") 
/DISCARD/ : {*(.ARM.*) *(.comment)} }
