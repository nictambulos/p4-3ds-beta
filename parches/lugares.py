
from p4 import *
import re
from slots import sl
AC={'á':0xdf,'é':0xe0,'í':0xe1,'ó':0xe2,'ú':0xe3,'ñ':0xe4,'¿':0xed,'¡':0xee}
E=lambda t:b''.join(bytes((0x80,AC[c])) if c in AC else c.encode('ascii') for c in t)
L="""Classroom Building, 1F=Aulas, 1er piso|Classroom Building, 2F=Aulas, 2do piso|Classroom Building, 3F=Aulas, 3er piso|Practice Building, 1F=Talleres, 1er piso|Practice Building, 2F=Talleres, 2do piso|Faculty Office=Sala de profesores|Nurse's Office=Enfermería|Counselor's Office=Sala del consejero|Men's Bathroom=Baño de hombres|Women's Bathroom=Baño de mujeres|Emergency Exit=Salida de emergencia|Calligraphy Room=Aula de caligrafía|Student Council Room=Consejo estudiantil|Library=Biblioteca|Announcement Room=Sala de anuncios|Computer Lab=Sala de informática|A/V Room=Sala audiovisual|Roof=Azotea|Meeting Room=Sala de reuniones|Science Room=Aula de ciencias|Home Ec Room=Aula de cocina|Sewing Room=Aula de costura|Storage Room=Almacén|Music Room=Aula de música|Biology Lab=Lab. de biología|Art Room=Aula de arte|Workshop=Taller|English Classroom=Aula de inglés|Sociology Classroom=Aula de sociología|Dojima Residence=Casa Dojima|Living Room=Sala de estar|Your Room=Tu habitación|Shopping District, North=Zona comercial, norte|Shopping District, South=Zona comercial, sur|Moel Gas=Gasolinera Moel|Yomenaido Bookstore=Librería Yomenaido|Velvet Room=Velvet Room|Daidara Metalworks=Metalistería Daidara|Marukyu Tofu=Tofu Marukyu|Shiroku Store=Tienda Shiroku|Bus Stop=Parada de autobús|Chinese Diner Aiya=Restaurante chino Aiya|Town Bulletin Board=Tablón del pueblo|Marutake Hobby Shop=Juguetería Marutake|Tatsuhime Shrine=Santuario Tatsuhime|Tatsumi Textiles=Textiles Tatsumi|Konishi Liquors=Licorería Konishi|Junes, West Entrance=Junes, entrada oeste|Elevator=Ascensor|Food Court=Patio de comidas|Samegawa Flood Plain=Orilla del Samegawa|Yasogami Front Gate=Entrada de Yasogami|Save Point=Punto de guardado|Your Shoe Locker=Tu casillero|Hallway to the Field=Pasillo al patio|Go Outside=Salir|TV=TV|Fridge=Nevera|Futon=Futón|Study Desk=Escritorio|Work Table=Mesa de trabajo|Sofa=Sofá|Kitchen=Cocina|Science Lab=Laboratorio|Dock=Muelle|Bushes=Arbustos|Mailbox=Buzón|Vending Machine=Máquina expendedora|Barber=Peluquería|Bicycle Shop=Tienda de bicis|Shelf=Estante|Notice Board=Tablón de avisos|Cushion=Cojín|Closed Store=Tienda cerrada|Pharmacy=Farmacia|Electronics Store=Electrónica|Capsule Machines=Máquinas de cápsulas|Tanabata Decoration=Adorno de Tanabata|Souzai Daigaku=Souzai Daigaku|Entrance=Entrada|Ominous Bedroom=Dormitorio siniestro|Twisted Shopping District=Zona comercial torcida|Former Konishi Liquors=Ex Licorería Konishi|Yukiko's Castle, Gate=Castillo Yukiko, puerta|Bathhouse, Changing Area=Baños, vestuario|Marukyu Striptease Seats=Striptease, butacas|Void Quest Title Screen=Void Quest, título|Void Quest Endgame=Void Quest, final|Secret Laboratory, Ext.=Lab. secreto, exterior|Heaven, Pearly Gates=Cielo, puertas|Magatsu Inaba=Magatsu Inaba|Ashihara Nakatsu=Ashihara Nakatsu|Old Man Daidara=Viejo Daidara|Old Lady Shiroku=Doña Shiroku"""
T=dict(x.split('=') for x in L.split('|'))
RX=[(r"Class (\d-\d)",r"Clase \1"),(r"Yukiko's Castle (\d+)F",r"Castillo Yukiko P\1"),(r"Steamy Bathhouse Hall (\d+)",r"Baños, sala \1"),(r"Marukyu Striptease (\d+)F",r"Striptease Marukyu P\1"),(r"Void Quest Chapter (\d+)",r"Void Quest, cap. \1"),(r"Secret Laboratory B(\d+)F",r"Lab. secreto S\1"),(r"Heaven, (\d+)\w\w Paradise",r"Cielo, paraíso \1"),(r"Magatsu Mandala World (\d+)",r"Mundo Mandala Magatsu \1"),(r"Yomotsu Hirasaka Path (\d+)",r"Yomotsu Hirasaka, vía \1")]
def aplicar(p):
    n=0; M=bytes(mem); q=[]
    for lo,hi,mx in ((0x5f2220,0x5f2c00,24),(0x5f40a0,0x5f50d0,25),(0x647e60,0x647e80,15),(0x649f90,0x649fb0,16)):
        for a,t in sl(lo,hi):
            s=T.get(t)
            if s is None:
                for r,x in RX:
                    if re.fullmatch(r,t): s=re.sub(r,x,t)
            if s is None: q.append(t); continue
            e=E(s)
            if len(e)>mx: q.append('LARGO %s %d'%(s,len(e))); continue
            k=max(len(t),len(e)); assert not any(M[a-B+len(t):a-B+k+1]),t
            i=rs+a-DA; assert p.dat[i:i+len(t)]==t.encode(); p.dat[i:i+k]=e.ljust(k,b'\0'); n+=1
    # dos nombres venian rotos de fabrica: el conversor del port tomo el texto " 6F" por una direccion (y al arrancar le suma 0x100000)
    for a,vi,nu in ((0x5f41b9,"Yukiko's Castle",'Castillo Yukiko P6'),(0x5f456a,'Marukyu Striptease','Striptease Marukyu P6')):
        r=a+len(vi); i=rs+a-DA; assert r in relocs and w(r)==0x47d2a0 and len(nu)==len(vi)+3 and p.dat[i:i+len(vi)]==vi.encode()
        x=int.from_bytes(nu[len(vi):].encode()+b'\0','little')-0x100000; p.dat[i:i+len(nu)+1]=nu[:len(vi)].encode()+x.to_bytes(4,'little'); n+=1
    print('lugares',n,'sin tocar',q)
