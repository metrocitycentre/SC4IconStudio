"""Extract the named PSD layers and emit the four-state template arrays."""
from PIL import Image
from pathlib import Path
import subprocess, csv, colorsys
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
    # Recolour the PSD zoning ring while retaining its luminance and alpha.
    original=Image.open(layers / 'Menu Icon Template_Ring_Zoning.png').convert('RGBA')
    for name,hue in [('ringCommercial',0.60),('ringIndustrial',0.135)]:
        recoloured=Image.new('RGBA',original.size)
        pixels=[]
        for r,g,b,a in original.getdata():
            h,s,v=colorsys.rgb_to_hsv(r/255,g/255,b/255)
            nr,ng,nb=colorsys.hsv_to_rgb(hue,s,v)
            pixels.append((round(nr*255),round(ng*255),round(nb*255),a))
        recoloured.putdata(pixels)
        data=recoloured.tobytes()
        f.write(f'static const unsigned char {name}[{len(data)}]={{\n')
        for i in range(0,len(data),32):f.write(','.join(map(str,data[i:i+32]))+',\n')
        f.write('};\n')
    f.write('static const unsigned char *rings[]={'+','.join([*(f'ring{i}' for i in range(len(names))),'ringCommercial','ringIndustrial'])+'};\n')
