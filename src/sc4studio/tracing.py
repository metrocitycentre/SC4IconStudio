"""Local contour tracing and colour sampling, ported from the reference tracer."""
from collections import deque
from PIL import Image
import warnings

T=64
MAX_PIXELS=32_000_000
MAX_BYTES=32*1024*1024

def load_image(path):
    from pathlib import Path
    if Path(path).stat().st_size>MAX_BYTES:raise ValueError('Image exceeds the 32 MB limit.')
    with warnings.catch_warnings():
        warnings.simplefilter('error',Image.DecompressionBombWarning)
        with Image.open(path) as im:
            if im.format not in ('JPEG','PNG','GIF'):raise ValueError('Choose a JPG, GIF or PNG image.')
            if im.width*im.height>MAX_PIXELS:raise ValueError('Image exceeds the 32 megapixel limit.')
            im.seek(0);return im.convert('RGBA')

def prepare(im):
    im=im.convert('RGBA');im.thumbnail((80,80),Image.Resampling.LANCZOS)
    # Scale smaller images up to the same 80-pixel fitting box.
    ratio=min(80/im.width,80/im.height)
    size=(max(1,round(im.width*ratio)),max(1,round(im.height*ratio)))
    im=im.resize(size,Image.Resampling.LANCZOS)
    left,top=(88-size[0])//2,(88-size[1])//2
    out=Image.new('RGBA',(88,88));out.paste(im,(left,top))
    return out,(left,top,*size)

def trace_thumb(im,bounds,square=False):
    """Trace 64x64 masks, smooth contour vertices and rasterize at 4x."""
    px=im.load();left,top,w,h=bounds;right=left+w-1;bottom=top+h-1
    opaque=sum(px[x,y][3]>220 for y in range(top,bottom+1) for x in range(left,right+1))*100>=w*h*95
    border=[px[x,y] for y in range(top,bottom+1) for x in range(left,right+1)
            if opaque and (x<=left+1 or x>=right-1 or y<=top+1 or y>=bottom-1) and px[x,y][3]>220]
    def quant(vals,p):
        return sorted(vals)[max(0,(len(vals)*p+99)//100-1)] if vals else 255
    bg=[quant([p[k] for p in border],50) for k in range(3)]
    diff=lambda p:max(abs(p[k]-bg[k]) for k in range(3))
    threshold=max(32,min(80,quant([diff(p) for p in border],80)+24 if border else 48))
    initial=set()
    for y in range(T):
        for x in range(T):
            hits=0
            for j in range(2):
                for i in range(2):
                    p=px[(x*2+i)*88//(T*2),(y*2+j)*88//(T*2)]
                    hits+=p[3]>70 and (not opaque or diff(p)>threshold)
            if hits>=2:initial.add((x,y))
    mask=set()
    for y in range(T):
        for x in range(T):
            count=sum((x+i,y+j) in initial for j in (-1,0,1) for i in (-1,0,1))
            if count>=4 or ((x,y) in initial and count>=3):mask.add((x,y))
    seen=set()
    for point in list(mask):
        if point in seen:continue
        seen.add(point);q=deque([point]);component=[]
        while q:
            x,y=q.popleft();component.append((x,y))
            for dy in (-1,0,1):
                for dx in (-1,0,1):
                    v=(x+dx,y+dy)
                    if v in mask and v not in seen:seen.add(v);q.append(v)
        if len(component)<3:mask.difference_update(component)
    edges={}
    def edge(x,y,d):edges.setdefault((x,y),set()).add(d)
    for x,y in mask:
        if (x,y-1) not in mask:edge(x,y,0)
        if (x+1,y) not in mask:edge(x+1,y,1)
        if (x,y+1) not in mask:edge(x+1,y+1,2)
        if (x-1,y) not in mask:edge(x,y+1,3)
    contours=[];steps=((1,0),(0,1),(-1,0),(0,-1))
    for sy in range(T+1):
        for sx in range(T+1):
            while edges.get((sx,sy)):
                x,y=sx,sy;d=min(edges[x,y]);prev=-1;v=[]
                for _ in range(4*T*T+1):
                    if d!=prev:v.append((x*256,y*256));prev=d
                    edges[x,y].remove(d);dx,dy=steps[d];x+=dx;y+=dy
                    if (x,y)==(sx,sy):break
                    options=edges.get((x,y),set())
                    d=next(((d+n)&3 for n in (1,0,3,2) if ((d+n)&3) in options),None)
                    if d is None:raise ValueError('Unable to close image contour.')
                if len(v)>=3:
                    contours.append([((v[i-1][0]+6*p[0]+v[(i+1)%len(v)][0])//8,
                                      (v[i-1][1]+6*p[1]+v[(i+1)%len(v)][1])//8) for i,p in enumerate(v)])
    coverage=[0]*(44*44)
    for row in range(112):
        y=(row*2+1)*T*256//224;cross=[]
        for v in contours:
            for i,p in enumerate(v):
                q=v[(i+1)%len(v)]
                if (p[1]>y)==(q[1]>y):continue
                cross.append(p[0]+int((q[0]-p[0])*(y-p[1])/(q[1]-p[1])))
        cross.sort();j=0
        for col in range(112):
            x=(col*2+1)*T*256//224
            while j<len(cross) and cross[j]<=x:j+=1
            if j&1:coverage[(8+row//4)*44+8+col//4]+=1
    sprite=bytearray(3872);total=0
    for y in range(44):
        for x in range(44):
            a=(coverage[y*44+x]*255+8)//16 if square or (x-22)**2+(y-22)**2<=196 else 0
            sprite[(y*44+x)*2]=a;total+=a
    if total<1000:raise ValueError('No usable silhouette found. Try a higher-contrast image.')
    for y in range(44):
        for x in range(44):
            if not square and (x-22)**2+(y-22)**2>196:continue
            s=sum(sprite[((y-2+j)*44+x-1+i)*2] for j in (-1,0,1) for i in (-1,0,1)
                  if 0<=x-1+i<44 and 0<=y-2+j<44)
            sprite[(y*44+x)*2+1]=s*72//900
    return bytes(sprite)

def colour_sprite(im,square=False):
    px=im.load();out=bytearray(44*44*4)
    for y in range(8,36):
        for x in range(8,36):
            if not square and (x-22)**2+(y-22)**2>196:continue
            samples=[px[((x-8)*3+i)*88//84,((y-8)*3+j)*88//84] for j in range(3) for i in range(3)]
            a=sum(p[3] for p in samples);k=(y*44+x)*4
            if a:out[k:k+4]=bytes([sum(p[c]*p[3] for p in samples)//a for c in range(3)]+[(a+4)//9])
    return bytes(out)

def trace_image(im,square=False):
    thumb,bounds=prepare(im)
    colours=colour_sprite(thumb,square)
    if not any(colours[3::4]):raise ValueError('Image is fully transparent.')
    return trace_thumb(thumb,bounds,square),colours

def sprite_preview(sprite):
    alpha=bytes(sprite[::2]);im=Image.new('RGBA',(44,44),(247,248,250,255))
    im.putalpha(Image.frombytes('L',(44,44),alpha));return im

def trace_variants(im):
    return trace_image(im),trace_image(im,square=True)
