"""Prepare embedded resources. Run from the repository root."""
from pathlib import Path
import gzip
import subprocess
from PIL import Image
Path('work').mkdir(exist_ok=True)
Path('app/src/logo.h').write_bytes(gzip.decompress(Path('assets/logo.h.gz').read_bytes()))
with Path('work/eggphotos.bin').open('wb') as out:
    for image in sorted(Path('assets/easter-egg').glob('*.webp')):
        with Image.open(image) as source:
            out.write(source.convert('RGBA').resize((873, 617)).tobytes('raw', 'BGRA'))
subprocess.run(['python3', 'work/resources.py'], check=True)
for name, section in [('resources', '.rsrc'), ('eggphotos', '.rdata')]:
    subprocess.run(['objcopy', '-I', 'binary', '-O', 'pe-x86-64', '-B', 'i386:x86-64',
                    '--rename-section', f'.data={section},alloc,load,readonly,data,contents',
                    f'work/{name}.bin', f'work/{name}.obj'], check=True)
