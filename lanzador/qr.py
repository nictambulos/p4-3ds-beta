# qr.py USUARIO REPO CARPETA : QR de la pagina del repo y QR que instala el lanzador desde FBI
import sys,qrcode
from qrcode.constants import ERROR_CORRECT_M
u,r,c=sys.argv[1:4]; b=f'https://github.com/{u}/{r}'
for n,t in(('qr_repo',b),('qr_lanzador',f'{b}/releases/latest/download/Persona4Beta.cia')):
    q=qrcode.QRCode(error_correction=ERROR_CORRECT_M,box_size=10,border=4); q.add_data(t); q.make(fit=True); q.make_image(fill_color='black',back_color='white').save(f'{c}/{n}.png'); print(n,t)
