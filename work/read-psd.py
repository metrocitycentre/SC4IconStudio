import struct
from PIL import Image
from pathlib import Path
b=Path('assets/Panda-Menu-Icon-Template.psd').read_bytes()
u16=lambda o:struct.unpack_from('>H',b,o)[0]
u32=lambda o:struct.unpack_from('>I',b,o)[0]
s16=lambda o:struct.unpack_from('>h',b,o)[0]
assert b[:6]==b'8BPS\x00\x01' and struct.unpack_from('>H',b,22)[0]==8
o=26
for _ in range(2):o+=4+u32(o)
layer_end=o+4+u32(o)
o+=4
info_end=o+4+u32(o);o+=4
count=s16(o);o+=2;layers=[]
for i in range(abs(count)):
 rect=struct.unpack_from('>iiii',b,o);o+=16;n=u16(o);o+=2;ch=[]
 for j in range(n):ch.append((s16(o),u32(o+2)));o+=6
 o+=12;extra=u32(o);o+=4;end=o+extra
 m=u32(o);o+=4+m;r=u32(o);o+=4+r
 name=b[o+1:o+1+b[o]].decode('macroman');o+=(b[o]+4)//4*4
 while o+12<=end:
  key=b[o+4:o+8];sz=u32(o+8)
  if key==b'luni':name=b[o+16:o+16+u32(o+12)*2].decode('utf-16be')
  o+=12+(sz+1)//2*2
 layers.append((name,rect,ch));o=end
def unpack(data,w,h):
 if not w or not h:return b''
 comp=struct.unpack_from('>H',data)[0]
 if comp==0:return data[2:2+w*h]
 if comp!=1:raise ValueError(comp)
 sizes=struct.unpack_from('>'+str(h)+'H',data,2);p=2+2*h;out=bytearray()
 for size in sizes:
  row=data[p:p+size];p+=size;i=0;line=bytearray()
  while i<len(row):
   n=row[i];i+=1
   if n<128:line.extend(row[i:i+n+1]);i+=n+1
   elif n>128:line.extend(row[i:i+1]*(257-n));i+=1
  if len(line)!=w:raise ValueError((len(line),w))
  out.extend(line)
 return bytes(out)
for name,(t,l,bot,r),channels in layers:
 w,h=r-l,bot-t;parts={}
 for cid,size in channels:
  data=b[o:o+size];o+=size
  if w and h and cid in [-1,0,1,2]:parts[cid]=Image.frombytes('L',(w,h),unpack(data,w,h))
 if w and h:
  im=Image.merge('RGBA',tuple(parts[k] for k in [0,1,2,-1]));can=Image.new('RGBA',(176,44));can.paste(im,(l,t))
  dest=Path('work/psd-layers');dest.mkdir(exist_ok=True)
  can.save(dest/(name+'.png'));print(name,can.getbbox())
