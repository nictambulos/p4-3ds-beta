#!/usr/bin/env python3
"""Rebuild English wiki pages while preserving original sprite palettes and frames."""
import argparse,json,struct,shutil,sys
from pathlib import Path
from PIL import Image
ROOT=Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT/'render'))
from lamina import lamina

def main():
 p=argparse.ArgumentParser()
 p.add_argument('source',type=Path,help='Original wiki.bin')
 p.add_argument('output',type=Path,help='New wiki.bin')
 a=p.parse_args()
 if a.source.resolve()==a.output.resolve():p.error('Use a separate output file')
 tr=json.loads((ROOT/'english.json').read_text())
 with a.source.open('rb') as f:
  magic,n,m,nv=struct.unpack('<4sIII',f.read(16))
  if magic!=b'WIK3' or nv!=72:raise ValueError('Unsupported wiki format')
  idx=[struct.unpack('<IHBB',f.read(8)) for _ in range(n)]
 shutil.copyfile(a.source,a.output)
 with a.source.open('rb') as src,a.output.open('r+b') as out:
  for pos,i,_,_ in idx:
   bio=tr['bio:'+str(i)].replace('starting Person of the protagonist',"protagonist's initial Persona")
   src.seek(pos);raw=src.read(512);pal=struct.unpack('<256H',raw)
   colors=[v for x in pal for v in ((x>>11&31)*255//31,(x>>5&63)*255//63,(x&31)*255//31)]
   table=Image.new('P',(1,1));table.putpalette(colors)
   im=lamina(i,bio).quantize(palette=table,dither=Image.Dither.NONE)
   out.seek(pos+512);out.write(im.transpose(Image.Transpose.ROTATE_270).tobytes())
 print('Rendered',n,'pages')

if __name__=='__main__':main()
