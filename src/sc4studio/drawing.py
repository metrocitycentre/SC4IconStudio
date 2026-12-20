"""Render a bounded declarative drawing. Model output is never executed."""
from PIL import Image,ImageDraw
import math
def drawing_sprite(drawing):
    if not isinstance(drawing,str) or len(drawing)>4000:raise ValueError('Invalid drawing')
    commands=[c.strip() for c in drawing.split(';') if c.strip()]
    if not 1<=len(commands)<=24:raise ValueError('Invalid command count')
    im=Image.new('L',(112,112));d=ImageDraw.Draw(im)
    def coord(x):return round(x*112/100)
    for cmd in commands:
        parts=cmd.split();op=parts[0]
        try:v=[int(n) for n in parts[1:]]
        except ValueError:raise ValueError('Invalid coordinates')
        if any(n<0 or n>100 for n in v):raise ValueError('Coordinates outside canvas')
        p=[coord(n) for n in v];fill=0 if op in ('H','Q','O') else 255
        if op in ('C','H') and len(p)==3:
            x,y,r=p;d.ellipse((x-r,y-r,x+r,y+r),fill=fill)
        elif op in ('E','O') and len(p)==4:
            x,y,rx,ry=p;d.ellipse((x-rx,y-ry,x+rx,y+ry),fill=fill)
        elif op in ('R','Q') and len(p)==4:
            x,y,w,h=p;d.rectangle((x,y,x+w,y+h),fill=fill)
        elif op=='P' and len(p)>=6 and len(p)%2==0:
            d.polygon(list(zip(p[::2],p[1::2])),fill=fill)
        elif op=='L' and len(p)==5:
            d.line(tuple(p[:4]),fill=fill,width=max(1,p[4]))
        elif op=='B' and len(p)==7:
            x,y,cx,cy,xx,yy,width=p
            points=[(round((1-t)**2*x+2*(1-t)*t*cx+t*t*xx),round((1-t)**2*y+2*(1-t)*t*cy+t*t*yy)) for t in [i/32 for i in range(33)]]
            d.line(points,fill=fill,width=max(1,width))
        else:raise ValueError('Unknown drawing command')
    small=im.resize((28,28),Image.Resampling.BOX);sp=bytearray(3872)
    for y in range(28):
        for x in range(28):
            if (x-14)**2+(y-14)**2<=196:sp[((y+8)*44+x+8)*2]=small.getpixel((x,y))
    if sum(sp[::2])<1000:raise ValueError('Empty drawing')
    for y in range(44):
        for x in range(44):
            if (x-22)**2+(y-22)**2>196:continue
            a=sum(sp[((y-2+j)*44+x-1+i)*2] for j in (-1,0,1) for i in (-1,0,1) if 0<=x-1+i<44 and 0<=y-2+j<44)
            sp[(y*44+x)*2+1]=a*72//900
    return bytes(sp)
