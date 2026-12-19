"""Build the reference renderer only for test fixture generation."""
from pathlib import Path
import subprocess, tempfile, shutil, zipfile, json, hashlib
from PIL import Image
ROOT=Path(__file__).resolve().parents[1]
def run(old:Path):
    src=old/'app/src'; dest=ROOT/'tests/fixtures';dest.mkdir(parents=True,exist_ok=True)
    main=(src/'main.c').read_text()
    with tempfile.TemporaryDirectory() as t:
        tmp=Path(t)
        for name in ['template.h','sprites.h','catalog.h','trace.c']:
            shutil.copy(src/name,tmp/name)
        shutil.copy(ROOT/'tools/reference.c',tmp/'reference.c')
        (tmp/'reference-render.inc').write_text(main[main.index('static void over('):main.index('static U be32(')])
        (tmp/'reference-encode.inc').write_text(main[main.index('static U be32('):main.index('static void settings(')])
        subprocess.run(['gcc','-O2','-fshort-wchar',str(tmp/'reference.c'),'-o',str(tmp/'reference')],check=True)
        subprocess.run([str(tmp/'reference'),str(dest)],check=True)
    raw=dest/'import-source.rgba'
    Image.frombytes('RGBA',(88,88),raw.read_bytes()).save(dest/'import-source.png')
    raw.unlink()
    manifest={p.name:{'size':list(Image.open(p).size),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(dest.glob('*.png'))}
    (dest/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n')
if __name__=='__main__':
    old=ROOT.parent/'repo-export'
    if old.exists():run(old)
    else:
        with tempfile.TemporaryDirectory() as t:
            with zipfile.ZipFile(ROOT/'snapshot/SC4IconStudio-v0.3.0-reference.zip') as z:z.extractall(t)
            run(Path(t))
