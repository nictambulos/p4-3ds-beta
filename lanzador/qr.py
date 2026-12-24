# qr.py USUARIO REPO CARPETA : QR de la pagina del repo y QR que instala el icono desde FBI
# el de instalar va directo al archivo (sin redirecciones) y con pocos cuadros, para que lo lea la camara de la 3DS
import sys,qrcode
from qrcode.constants import ERROR_CORRECT_L,ERROR_CORRECT_M
u,r,c=sys.argv[1:4]
for n,t,e,s in(('qr_repo',f'https://github.com/{u}/{r}',ERROR_CORRECT_M,8),('qr_instalar',f'https://raw.githubusercontent.com/{u}/{r}/main/P4.cia',ERROR_CORRECT_L,14)):
    q=qrcode.QRCode(error_correction=e,box_size=s,border=4); q.add_data(t); q.make(fit=True); q.make_image(fill_color='black',back_color='white').save(f'{c}/{n}.png'); print(n,q.version,q.modules_count,t)
