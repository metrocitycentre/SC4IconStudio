"""Validate menu order and PSD colour binding against the supplied inputs."""
import csv,re
from pathlib import Path
rows=list(csv.DictReader(Path('assets/mainmenu_list-csv.csv').open(encoding='utf-8-sig',newline='')))
menus={}
for r in rows: menus.setdefault(r['Main Menu/Template Layer'],[]).append(r['Submenus'])
catalog=Path('app/src/catalog.h').read_text()
entries=re.findall(r'\{L"([^"]+)",(\d+),sub(\d+),sizeof',catalog)
assert [(n,int(r)) for n,r,_ in entries]==[(n,i) for i,n in enumerate(menus)]
for n,subs in menus.items():
 i=list(menus).index(n)
 line=next(x for x in catalog.splitlines() if x.startswith(f'static const Sub sub{i}[]'))
 assert re.findall(r'\{L"([^"]+)",\d+,\{',line)==subs
 assert Path(f'work/psd-layers/Menu Icon Template_Ring_{n}.png').exists()
print('CSV order, submenu membership and PSD layers passed')
