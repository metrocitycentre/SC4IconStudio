"""Extract unchanged pixel assets and taxonomy from the v0.3.0 snapshot."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter
import re,json
ROOT=Path(__file__).resolve().parents[1]
SRC=ROOT.parent/'repo-export/app/src'
if not SRC.exists():
    import tempfile,zipfile
    tmp=tempfile.TemporaryDirectory()
    with zipfile.ZipFile(ROOT/'snapshot/SC4IconStudio-v0.3.0-reference.zip') as z:z.extractall(tmp.name)
    SRC=Path(tmp.name)/'app/src'
def nums(s):return bytes(map(int,re.findall(r'\d+',s)))
def array(text,name):
    return nums(re.search(r'\b'+name+r'(?:\[[^\]]*\])+\s*=\s*\{(.*?)\};',text,re.S)[1])
t=(SRC/'template.h').read_text()
for n in ['background','ring0','ring1','ring2','ring3','ring4','ringCommercial','ringIndustrial']:
    b=array(t,n);assert len(b)==176*44*4
    (ROOT/'assets/icons'/f'{n}.rgba').write_bytes(b)
s=(SRC/'sprites.h').read_text()
names=re.findall(r'"([^"]+)"',s.splitlines()[0])
b=array(s,'sprites');assert len(b)==len(names)*3872,(len(b),len(names))
(ROOT/'assets/icons/sprites.dat').write_bytes(b)
c=(SRC/'catalog.h').read_text()
subs={}
for i,body in re.findall(r'static const Sub sub(\d+)\[\]=\{(.*?)\};',c,re.S):
    subs[int(i)]=[{'name':name,'icons':list(map(int,ids.split(',')))} for name,count,ids in re.findall(r'\{L"([^"]+)",(\d+),\{([\d,]+)\}\}',body)]
menus=[{'name':name,'ring':int(ring),'submenus':subs[int(idx)]} for name,ring,idx in re.findall(r'\{L"([^"]+)",(\d+),sub(\d+),sizeof',c)]
(ROOT/'assets/icons/catalog.json').write_text(json.dumps({'names':names,'menus':menus},indent=2)+'\n')
l=(SRC/'logo.h').read_text();b=array(l,'logoPixels');assert len(b)==320*41*4
im=Image.frombytes('RGBA',(320,41),b,'raw','BGRA')
# White backing in the legacy wordmark is made transparent for the dark UI.
px=im.load()
for y in range(im.height):
 for x in range(im.width):
  r,g,b,a=px[x,y]
  if min(r,g,b)>245:px[x,y]=(r,g,b,0)
im.save(ROOT/'assets/theme/wordmark.png')
# Decorative artwork only. These crops contain no controls or text.
def crop(name,box,out):
 im=Image.open(ROOT/'assets/reference'/name).crop(box).convert('RGBA')
 mask=Image.new('L',im.size,0);d=ImageDraw.Draw(mask)
 d.rectangle((12,8,im.width-12,im.height-8),fill=255)
 mask=mask.filter(ImageFilter.GaussianBlur(8));im.putalpha(mask);im.save(ROOT/'assets/theme'/out)
crop('main.webp',(530,42,1120,179),'banner.png')
crop('main.webp',(9,670,261,849),'sidebar.png')
