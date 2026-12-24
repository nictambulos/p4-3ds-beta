SECTIONS{ .T 0x31a2e0:{*(.t) *(.rodata* .text*)} ASSERT(SIZEOF(.T)<=1392,"T") /DISCARD/ : {*(.ARM.*) *(.comment)} }
