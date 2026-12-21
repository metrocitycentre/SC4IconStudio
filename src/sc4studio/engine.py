"""Pixel-compatible v0.3.0 four-state compositor.

The arrays are the original PSD-derived RGBA layers and two-byte sprite
coverage/shadow pairs. Integer rounding deliberately follows the reference.
"""
from functools import lru_cache
from pathlib import Path
import json
from PIL import Image
import sys
ROOT = Path(__file__).resolve().parents[2]
if (Path(sys.argv[0]).resolve().parent / "assets/icons").is_dir():
    ROOT = Path(sys.argv[0]).resolve().parent
ASSETS = ROOT / "assets"
ICONS = ASSETS / "icons"
CATALOG = json.loads((ICONS / "catalog.json").read_text())
BACKGROUND = (ICONS / "background.rgba").read_bytes()
RINGS = [(ICONS / (n + ".rgba")).read_bytes() for n in
         ("ring0","ring1","ring2","ring3","ring4","ringCommercial","ringIndustrial")]
SPRITES = (ICONS / "sprites.dat").read_bytes()

def over(dst, src):
    a, b = src[3], dst[3]
    oa = a*255 + b*(255-a)
    if not oa:
        return (0,0,0,0)
    return tuple((src[k]*a*255 + dst[k]*b*(255-a) + oa//2)//oa for k in range(3)) + ((oa+127)//255,)

def palette(menu, sub):
    if menu == 1 and sub == 1: return 5
    if menu == 1 and sub == 2: return 6
    return CATALOG["menus"][menu]["ring"]

@lru_cache(maxsize=512)
def render(menu: int, sub: int, icon: int) -> Image.Image:
    return render_sprite(menu, sub, SPRITES[icon*3872:(icon+1)*3872])

def render_sprite(menu: int, sub: int, sprite: bytes, colours: bytes | None = None) -> Image.Image:
    if len(sprite) != 3872: raise ValueError("Expected 44×44 coverage/shadow pairs")
    if colours is not None and len(colours) != 44*44*4: raise ValueError("Invalid colour sprite")
    ring = RINGS[palette(menu, sub)]
    out = bytearray(176*44*4)
    for y in range(44):
        for x in range(176):
            p=(y*176+x)*4; cell=x//44; lx=x%44; q=(y*44+lx)*2
            dst=BACKGROUND[p:p+4]
            shadow=sprite[q+1]
            if colours is not None:
                opacity=0
                for j in range(-1,2):
                    for i in range(-1,2):
                        xx,yy=lx-1+i,y-2+j
                        if 0<=xx<44 and 0<=yy<44: opacity+=colours[(yy*44+xx)*4+3]
                shadow=opacity*72//900
            dst=over(dst,(14,22,42,shadow))
            if colours is not None:
                col=list(colours[q//2*4:q//2*4+4])
                if cell==0:
                    gray=(col[0]*77+col[1]*150+col[2]*29)//256
                    col[:3]=[(gray+145)//2]*3
                if cell==1:col[:3]=[v*205//255 for v in col[:3]]
                dst=over(dst,col)
            else:
                face=((145,148,157,sprite[q]) if cell==0 else (199,205,221,sprite[q]) if cell==1 else (247,248,250,sprite[q]) if cell==2 else (255,255,255,sprite[q]))
                dst=over(dst,face)
            dst=over(dst,ring[p:p+4])
            out[p:p+4]=bytes(dst)
    return Image.frombytes("RGBA",(176,44),bytes(out))

@lru_cache(maxsize=512)
def thumbnail(menu,sub,icon):
    return render(menu,sub,icon).crop((44,0,88,44))
