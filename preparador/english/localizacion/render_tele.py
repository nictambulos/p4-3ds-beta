"""Localize the two text fields in P4TV records, preserving images and offsets."""
import json,re,struct
from labels import translate_label
from pathlib import Path
import argparse
root=Path(__file__).resolve().parent
p=argparse.ArgumentParser()
p.add_argument('source',type=Path,help='Folder containing original tele.bin and abajo.bin')
p.add_argument('output',type=Path,help='New tele.bin')
args=p.parse_args()
src=args.source
if (src/'tele.bin').resolve()==args.output.resolve():p.error('Use a separate output file')
b=bytearray((src/'tele.bin').read_bytes())
fixed=(src/'abajo.bin').read_bytes()[32:]
h=struct.unpack_from('<4sI6I6III',b)
assert h[0]==b'P4TV'
tr=json.loads((root/'english.json').read_text())
def width(font,s):
 o,inc,n=struct.unpack_from('<IHH',fixed,512+8*48+8*font)
 m=fixed[o:o+256]; total=0
 for c in s.encode('utf8').decode('utf8'):
  u=ord(c)
  if u>=320: u=ord('?')
  elif u>=256: u=ord('?')
  j=m[u]
  if j: total+=struct.unpack_from('<H',fixed,o+256+(j-1)*12+8)[0]
 return total>>4
def fit(s,f,mx,limit):
 s=' '.join(s.split()).replace('’',"'").replace('…','...')
 while len(s.encode())>=limit or width(f,s)>mx:
  if not s:return ''
  s=s[:-1].rstrip(' ,.;:')
  if len((s+'...').encode())<limit and width(f,s+'...')<=mx:return s+'...'
 return s
for cat in range(6):
 for i in range(h[2+cat]):
  off=h[8+cat]+i*h[1]
  val,f,_,a,c=struct.unpack_from('<HBB60s64s',b,off)
  a=a.split(b'\0')[0].decode(); c=c.split(b'\0')[0].decode()
  def local(s):
   if s.isupper():return translate_label(s)
   if 'tele:'+s not in tr:return s
   t=tr['tele:'+s]
   # Preserve proper names, capitalization, and numeric multipliers.
   if s.isupper():return translate_label(s)
   if re.fullmatch(r'[\w-]+',s):return s
   if s.startswith('El Dorado Beast'):return s.replace('El Dorado Beast','El Dorado Beast')
   return t
  a=local(a);c=local(c)
  f=3 if width(3,a)<=200 and len(a.encode())<60 else 2
  a=fit(a,f,202,60);c=fit(c,0,204,64)
  struct.pack_into('<HBB60s64s',b,off,val,f,0,a.encode(),c.encode())
args.output.write_bytes(b)
print('Localized P4TV records:',sum(h[2:8]))
