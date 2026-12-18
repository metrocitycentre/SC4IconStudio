from PIL import Image
from pathlib import Path
def data(n,offset):
 im=Image.new('RGBA',(176,44)); im.alpha_composite(Image.open(f'work/base{n}.png').convert('RGBA'),offset)
 return im.tobytes()
with open('app/src/template.h','w') as f:
 for name,n,off in [('background',1,(4,4))]+[(f'ring{i}',n,(3,3)) for i,n in enumerate([6,4,3,5,2])]:
  b=data(n,off)
  f.write(f'static const unsigned char {name}[{len(b)}]={{\n')
  for i in range(0,len(b),32):f.write(','.join(map(str,b[i:i+32]))+',\n')
  f.write('};\n')
 f.write('static const unsigned char *rings[]={ring0,ring1,ring2,ring3,ring4};\n')
