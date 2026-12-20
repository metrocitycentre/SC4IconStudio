"""Compose the original MCC geometry with the actual empty Civic PSD badge."""
from pathlib import Path
import sys
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
sys.path[:0]=[str(ROOT/'src'),str(ROOT/'tools')]
from make_app_icon import make_base, S, SIZES, THEME
from sc4studio.engine import render_sprite
base=make_base(Image.open(THEME/'mcc-chainlink.webp'))
# Normal-state tile from the original Civic PSD-derived background and ring.
badge=render_sprite(4,0,bytes(3872)).crop((44,0,88,44))
badge=badge.resize((round(S*.36),round(S*.36)),Image.Resampling.LANCZOS)
base.alpha_composite(badge,(round(S*.63),round(S*.63)))
base.save(THEME/'mcc-studio-master.png')
for n in SIZES:base.resize((n,n),Image.Resampling.LANCZOS).save(THEME/f'mcc-studio-{n}.png')
base.save(THEME/'mcc-studio.ico',sizes=[(n,n) for n in SIZES])
