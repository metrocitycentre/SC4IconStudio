"""Original, reproducible Metropolitan Theme artwork. No screenshot backgrounds."""
from PIL import Image, ImageDraw, ImageFilter
from pathlib import Path
import random, math
R=random.Random(31)
W,H=1200,820
im=Image.new('RGB',(W,H))
p=im.load()
for y in range(H):
 for x in range(W):
  glow=math.exp(-((x-740)/290)**2-((y-92)/80)**2)
  base=(5,20,41) if x>=206 else (5,17,35)
  p[x,y]=tuple(min(255,int(v+g*glow+max(0,1-y/150)*k)) for v,g,k in zip(base,(12,33,75),(2,10,18)))
d=ImageDraw.Draw(im)
def skyline(box,seed):
 x0,y0,x1,y1=box; rr=random.Random(seed); w=x1-x0; h=y1-y0
 layer=Image.new('RGBA',im.size); ld=ImageDraw.Draw(layer)
 for x in range(x0,x1):
  t=(x-(x0+x1)/2)/(w*.5)
  a=int(85*max(0,1-t*t))
  ld.line((x,y0,x,y1),fill=(22,92,255,a))
 layer=layer.filter(ImageFilter.GaussianBlur(18)); im.paste(layer,(0,0),layer)
 dr=ImageDraw.Draw(im)
 for depth in range(3):
  x=x0
  while x<x1:
   bw=rr.randint(max(5,w//48),max(10,w//20)); bh=rr.randint(int(h*.16),int(h*(.48+.19*depth)))
   if depth==2 and abs(x-(x0+x1)/2)<w*.1: bh=int(h*.87)
   bottom=y1-depth*2; top=bottom-bh
   col=[(13,39,73),(8,27,53),(4,17,35)][depth]
   dr.rectangle((x,top,min(x+bw,x1),bottom),fill=col)
   dr.line((x,top,min(x+bw,x1),top),fill=(26,75,124))
   if rr.random()<.35: dr.line((x+bw//2,top,x+bw//2,top-rr.randint(4,13)),fill=(46,100,159))
   for yy in range(top+4,bottom-2,5):
    for xx in range(x+3,min(x+bw-1,x1),4):
     if rr.random()<.43:
      c=rr.choice([(239,177,66),(84,170,234),(36,94,153),(255,211,117)])
      dr.rectangle((xx,yy,xx+1,yy+1),fill=c)
   x+=bw+rr.randint(1,4)
 dr.line((x0,y1,x1,y1),fill=(36,167,247),width=2)
skyline((414,22,865,132),11)
skyline((5,570,198,736),14)
# Distinctive broadcast towers, illuminated crowns and soft waterfront lights.
def tower(x,base,height):
 dr=ImageDraw.Draw(im); top=base-height
 dr.polygon([(x-4,base),(x-2,top+26),(x+2,top+26),(x+4,base)],fill='#102e50')
 dr.line((x,top,x,base),fill='#66c9ff',width=1)
 dr.polygon([(x-10,top+23),(x+10,top+23),(x+6,top+29),(x-6,top+29)],fill='#163a60')
 dr.line((x-10,top+23,x+10,top+23),fill='#f2c75b',width=2)
 dr.line((x-6,top+28,x+6,top+28),fill='#58bfff',width=1)
tower(715,130,107)
tower(101,734,143)
light=Image.new('RGBA',im.size); ld=ImageDraw.Draw(light)
for x,y,w in [(640,130,100),(743,130,80),(101,736,95)]:
 ld.ellipse((x-w//2,y-3,x+w//2,y+3),fill=(30,158,255,180))
glow=light.filter(ImageFilter.GaussianBlur(8));im.paste(glow,(0,0),glow)
d=ImageDraw.Draw(im)
# Architectural framing and panel surfaces
def panel(box, fill, edge, radius=10):
 d.rounded_rectangle(box,radius,fill=fill,outline=edge,width=1)
d.line((0,132,1200,132),fill='#32618e')
d.line((204,142,204,764),fill='#244c75')
panel((216,184,1186,541),'#0a2040','#32618e')
panel((216,551,1186,766),'#0a2040','#32618e')
panel((230,565,925,750),'#102d50','#32618e')
# fine checkerboard behind transparent four-state render
for y in range(569,747,8):
 for x in range(234,922,8):
  d.rectangle((x,y,min(x+7,921),min(y+7,746)),fill=('#152b3e' if ((x-234)//8+(y-569)//8)%2 else '#1c3449'))
for y in range(766,788,4):
 d.line((0,y,W,y),fill='#102e50')
for x in range(-240,1500,35):
 d.line((600+(x-600)//3,766,x,788),fill='#163e66')
panel((3,789,1196,818),'#081a32','#32618e',6)
d.line((12,788,1185,788),fill='#008cff')
# Sidebar section separators and base for version
d.line((16,303,190,303),fill='#32618e')
d.line((16,754,190,754),fill='#32618e')
Path('work/metropolitan.bin').write_bytes(im.convert('RGBA').tobytes('raw','BGRA'))
Path('assets/theme').mkdir(exist_ok=True)
im.save('assets/theme/metropolitan-art.png',optimize=True)
