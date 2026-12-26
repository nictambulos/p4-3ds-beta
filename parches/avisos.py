AC={'á':0xdf,'é':0xe0,'í':0xe1,'ó':0xe2,'ú':0xe3,'ñ':0xe4,'ü':0xe5,'Á':0xe6,'¿':0xed,'¡':0xee}
E=lambda t:b''.join(bytes((0x80,AC[c])) if c in AC else c.encode('ascii') for c in t)
A=[(0x636a70,64,'No memory','No hay tarjeta SD.\n'),(0x636ab0,80,'The memory','La tarjeta SD no tiene formato.\n¿Darle formato?\n'),
(0x636b00,144,'Formatting','Dando formato...\nNo saques la tarjeta SD\nni apagues la consola.\n'),(0x636b90,32,'Format failed','Error al dar formato.\n'),
(0x636bb0,96,'Save file','Ya hay una partida guardada aquí.\nSe perderán los datos anteriores.\n¿Sobrescribir?\n'),(0x636c10,80,'Create','¿Crear una partida nueva\nen la tarjeta SD?\n'),
(0x636c60,144,'Insuff','No hay espacio suficiente\nen la tarjeta SD.\nSe necesitan al menos 230 KB.\n'),(0x636cf0,160,'Saving','Guardando en la tarjeta SD...\nNo saques la tarjeta\nni apagues la consola.\n'),
(0x636d90,32,'Save failed','No se pudo guardar.\n'),(0x636db0,24,'Save succ','Guardado.\n'),(0x636dc8,24,'Exit?','¿Salir?\n'),(0x636de0,32,'Load this','¿Cargar esta partida?\n'),
(0x636e00,32,'Loading','Cargando datos...\n'),(0x636e20,32,'Load succ','Partida cargada.\n'),(0x636e40,32,'Load failed','No se pudo cargar.\n'),(0x636e60,64,'Checking','Comprobando la tarjeta SD...\n'),
(0x636ea0,176,'No memory','No hay tarjeta SD.\nPara guardar necesitas una con\nal menos 230 KB libres.\n¿Empezar de todos modos?\n'),(0x636f50,32,'Save new','¿Guardar nuevo ciclo?\n'),
(0x636f70,208,'Some data','Parte de los datos del ciclo anterior\npasará a la nueva partida si cargas\neste archivo y vuelves a empezar.\nSi sobrescribes tu partida anterior\ncon este ciclo, la perderás.\n'),
(0x637040,80,'Return','¿Volver al título sin guardar\nlos datos del nuevo ciclo?\n'),(0x637090,48,'Data is','Datos dañados. No se pueden cargar.\n'),
(0x6370c0,160,'Insuff','No hay espacio suficiente en la SD.\nSe necesitan al menos 230 KB\npara guardar.\n¿Empezar de todos modos?\n'),(0x637160,60,'Data could','No se pudo guardar bien la partida.\n')]
def aplicar(p,RO):
    for a,n,ini,t in A:
        i=a-RO; h=b'\xf2\x05\xff\xff\xf1A'; assert p.dat[i:i+6]==h and p.dat[i+6:i+6+len(ini)]==ini.encode(),hex(a)
        s=h+E(t); assert len(s)<n,(t,len(s),n); e=p.dat.index(b'\0',i)-i; p.dat[i:i+max(len(s),e)]=s.ljust(max(len(s),e),b'\0'); assert p.dat[i+len(s)]==0
    for a in (0x763674,0x763788):
        i=a-RO; assert p.dat[i:i+7]==b'Yes\0No\0'; p.dat[i:i+4]=E('Sí')+b'\0'
