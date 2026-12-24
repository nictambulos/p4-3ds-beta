matriz_o = 0x1040fc; flecha = 0x481b08;
SECTIONS{ .S 0x281df0:{*(.s.0) *(.s.1) *(.rodata* .text*)} ASSERT(SIZEOF(.S)<=972,"S") .R 0x318974:{*(.r.0)} ASSERT(SIZEOF(.R)<=536,"R") /DISCARD/ : {*(.ARM.*) *(.comment)} }
