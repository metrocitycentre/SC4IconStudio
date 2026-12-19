"""Feather decorative-only artwork for compositing over the Qt atmosphere."""
from pathlib import Path
from PIL import Image,ImageChops
T=Path(__file__).resolve().parents[1]/'assets/theme'
def smooth(v):
    v=max(0,min(1,v));return v*v*(3-2*v)
def prepare(name,top,side,bottom,remove_lines=()):
    im=Image.open(T/(name+'-source.png')).convert('RGBA')
    w,h=im.size
    # Remove horizontal rules inherited from the reference's decorative crop.
    rgb=im.convert('RGB');pix=rgb.load()
    for y in remove_lines:
        if 0<y<h-1:
            for x in range(w):
                a,b=pix[x,y-1],pix[x,y+1]
                pix[x,y]=tuple((u+v)//2 for u,v in zip(a,b))
    im=rgb.convert('RGBA');alpha=Image.new('L',(w,h))
    alpha.putdata([round(255*smooth(x/side)*smooth((w-1-x)/side)*
        smooth(y/top)*smooth((h-1-y)/bottom)) for y in range(h) for x in range(w)])
    im.putalpha(alpha);im.save(T/(name+'.png'))
prepare('banner',42,85,9,range(26,32))
prepare('sidebar',65,48,5)
