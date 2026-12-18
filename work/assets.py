"""Extract the named PSD layers and emit the four-state template arrays."""
from PIL import Image
from pathlib import Path
import subprocess, csv
subprocess.run(['python3','work/read-psd.py'],check=True)
with open('assets/mainmenu_list-csv.csv',encoding='utf-8-sig',newline='') as f:
    names=list(dict.fromkeys(row['Main Menu/Template Layer'] for row in csv.DictReader(f)))
layers=Path('work/psd-layers')
with open('app/src/template.h','w') as f:
    def emit(name, filename):
        im=Image.open(layers / (filename+'.png')).convert('RGBA')
        assert im.size==(176,44)
        b=im.tobytes()
        f.write(f'static const unsigned char {name}[{len(b)}]={{\n')
        for i in range(0,len(b),32):f.write(','.join(map(str,b[i:i+32]))+',\n')
        f.write('};\n')
    emit('background','Button Background')
    for i,name in enumerate(names):emit(f'ring{i}','Menu Icon Template_Ring_'+name)
    f.write('static const unsigned char *rings[]={'+','.join(f'ring{i}' for i in range(len(names)))+'};\n')
