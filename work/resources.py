from PIL import Image,ImageDraw
import math,struct
from io import BytesIO
from pathlib import Path
p16=lambda x:struct.pack('<H',x)
p32=lambda x:struct.pack('<I',x)
def wide(s):return (s+'\0').encode('utf-16le')
def pad(b):return b+b'\0'*((-len(b))%4)
def block(key,value=b'',kind=1,children=()):
 b=pad(p16(0)+p16(len(value)//2 if kind else len(value))+p16(kind)+wide(key))
 b=pad(b+value)
 for c in children:b=pad(b+c)
 return p16(len(b))+b[2:]
fixed=struct.pack('<13I',0xfeef04bd,0x10000,0x00000001,0x00020001,0x00000001,0x00020001,0x3f,0,0x40004,1,0,0,0)
# version 0.1.2
fixed=struct.pack('<13I',0xfeef04bd,0x10000,0,0x00020001,0,0x00020001,0x3f,0,0x40004,1,0,0,0)
strings={'CompanyName':'SC4 Icon Studio','FileDescription':'SC4 Icon Studio','FileVersion':'0.2.1','ProductName':'SC4 Icon Studio','ProductVersion':'0.2.1','OriginalFilename':'SC4 Icon Studio.exe'}
st=block('040904B0',children=[block(k,wide(v)) for k,v in strings.items()])
version=block('VS_VERSION_INFO',fixed,0,[block('StringFileInfo',children=[st]),block('VarFileInfo',children=[block('Translation',p16(1033)+p16(1200),0)])])
S=1024
im=Image.new('RGBA',(S,S));d=ImageDraw.Draw(im)
d.ellipse((42,42,982,982),fill=(13,24,46),outline=(234,183,59),width=45)
d.ellipse((91,91,933,933),fill=(58,81,133))
d.ellipse((115,115,909,909),outline=(103,135,190),width=12)
cx,cy,r=510,435,260
d.ellipse((cx-r,cy-r,cx+r,cy+r),outline=(247,249,255),width=27)
for i in range(8):
 a=i*math.pi/4;x=cx+r*math.cos(a);y=cy+r*math.sin(a)
 d.line((cx,cy,x,y),fill=(247,249,255),width=17)
 d.rounded_rectangle((x-28,y-4,x+28,y+48),radius=10,fill=(247,249,255))
d.line((320,815,510,435,700,815),fill=(247,249,255),width=34)
d.line((286,819,734,819),fill=(247,249,255),width=30)
d.ellipse((484,409,536,461),fill=(234,183,59))
sizes=[16,32,48,64,128,256]; icons=[]
for size in sizes:
 b=BytesIO();im.resize((size,size),Image.Resampling.LANCZOS).save(b,format='PNG');icons.append(b.getvalue())
im.save('work/studio.ico',sizes=[(x,x) for x in sizes])
group=p16(0)+p16(1)+p16(len(sizes))
for i,(size,blob) in enumerate(zip(sizes,icons),1):
 group+=struct.pack('<BBBBHHIH',size%256,size%256,0,0,1,32,len(blob),i)
resources={3:{i:b for i,b in enumerate(icons,1)},14:{1:group},16:{1:version}}
buf=bytearray(); patches=[]
def alloc(n):
 off=len(buf);buf.extend(b'\0'*n);return off
def put(o,fmt,*v):struct.pack_into(fmt,buf,o,*v)
def directory(entries,level):
 off=alloc(16+8*len(entries));put(off,'<IIHHHH',0,0,0,0,0,len(entries))
 for i,(key,val) in enumerate(sorted(entries.items())):
  if level==0: child=directory(val,1);target=child|0x80000000
  elif level==1: child=directory({1033:val},2);target=child|0x80000000
  else:
   target=alloc(16);patches.append((target,val))
  put(off+16+i*8,'<II',key,target)
 return off
directory(resources,0)
for entry,data in patches:
 while len(buf)%4:buf.append(0)
 pos=len(buf);buf.extend(data);put(entry,'<IIII',pos,len(data),0,0)
Path('work/resources.bin').write_bytes(buf)
Path('work/resource-patches.txt').write_text('\n'.join(str(e) for e,_ in patches))
