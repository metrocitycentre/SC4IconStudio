"""Generate a reusable MCC chain-link application icon with a configurable badge.

The supplied logo's alpha defines the geometry. The badge is drawn independently
at high resolution, so future MCC apps can share this base.
"""
from pathlib import Path
from PIL import Image, ImageDraw, ImageChops
import argparse

ROOT=Path(__file__).resolve().parents[1]
THEME=ROOT/'assets/theme'
S=1024
SIZES=(16,24,32,48,64,128,256)

def civic_badge(size):
    im=Image.new('RGBA',(size,size));d=ImageDraw.Draw(im)
    def box(v):return tuple(round(x*size) for x in v)
    d.ellipse(box((.02,.02,.98,.98)),fill='#0C3156',outline='#20C7FF',width=max(2,size//25))
    d.ellipse(box((.085,.085,.915,.915)),fill='#103256',outline='#D79025',width=max(1,size//85))
    orange='#FF9E21';light='#FFD173'
    d.polygon([box((.20,.42)),box((.50,.22)),box((.80,.42))],fill=orange)
    d.line([box((.24,.42)),box((.76,.42))],fill=light,width=max(1,size//55))
    d.rectangle(box((.23,.44,.77,.49)),fill=orange)
    for x in (.28,.43,.58):
        d.rectangle(box((x,.49,x+.10,.69)),fill=orange)
    d.rectangle(box((.22,.70,.78,.75)),fill=orange)
    d.rectangle(box((.18,.76,.82,.81)),fill=orange)
    return im

def make_base(logo):
    logo=logo.convert('RGBA');bounds=logo.getchannel('A').getbbox()
    if not bounds:raise ValueError('Logo has no visible pixels')
    logo=logo.crop(bounds);logo.thumbnail((int(S*.86),int(S*.86)),Image.Resampling.LANCZOS)
    # Resize upward as well when the source is smaller than the target.
    ratio=min(S*.86/logo.width,S*.86/logo.height)
    logo=logo.resize((round(logo.width*ratio),round(logo.height*ratio)),Image.Resampling.LANCZOS)
    alpha=logo.getchannel('A')
    gradient=Image.new('RGBA',logo.size)
    px=gradient.load()
    for y in range(logo.height):
        t=y/max(1,logo.height-1)
        for x in range(logo.width):
            lift=max(0,1-abs(x/logo.width-.28)*2)*.12
            px[x,y]=(int(14+15*(1-t)),int(105+69*(1-t)+65*lift),int(165+73*(1-t)),255)
    gradient.putalpha(alpha)
    out=Image.new('RGBA',(S,S));out.alpha_composite(gradient,((S-logo.width)//2,(S-logo.height)//2))
    return out

def compose_icon(logo, badge_renderer=civic_badge):
    """Composite an arbitrary RGBA badge renderer onto the shared MCC base."""
    base=make_base(logo)
    badge=badge_renderer(round(S*.30)).convert('RGBA')
    if badge.size != (round(S*.30),round(S*.30)):
        badge=badge.resize((round(S*.30),round(S*.30)),Image.Resampling.LANCZOS)
    base.alpha_composite(badge,(round(S*.685),round(S*.685)))
    return base

def main():
    parser=argparse.ArgumentParser();parser.add_argument('--badge-image',type=Path,help='Optional transparent PNG badge')
    args=parser.parse_args()
    renderer=(lambda size:Image.open(args.badge_image).convert('RGBA')) if args.badge_image else civic_badge
    base=compose_icon(Image.open(THEME/'mcc-chainlink.webp'),renderer)
    base.save(THEME/'mcc-studio-master.png')
    for size in SIZES:
        base.resize((size,size),Image.Resampling.LANCZOS).save(THEME/f'mcc-studio-{size}.png')
    base.save(THEME/'mcc-studio.ico',sizes=[(n,n) for n in SIZES])
if __name__=='__main__':main()
