"""Build the menu order from the supplied CSV and bind icons to PSD layer names."""
import csv,re,json
from pathlib import Path
names=re.findall(r'"([^"]+)"',Path('app/src/sprites.h').read_text().splitlines()[0])
lookup={n.lower():i for i,n in enumerate(names)}
# Curated icon suggestions for each standard submenu. Ring colour follows the
# main menu's named PSD layer, regardless of the selected submenu.
suggestions={
'Landscape':{
 'Terrain':'Mountain;Park path;Dam;Pond and reeds',
 'Flora':'Tree;Park trees;Botanical leaf;Botanical garden;Forest reserve',
 'Fauna':'Dog park;Tree leaf;Nature trail',
 'Custom':'Park trees;Fountain;Public garden;Harbour park'},
'Zoning':{
 'Residential':'House;Apartment tower;Solar house',
 'Commercial':'Office building;Shop;Commercial tower;Market stall',
 'Industrial':'Factory;Warehouse;Industrial warehouse'},
'Transportation':{
 'Roads':'Road;Car;Traffic light;Road maintenance;Bridge',
 'Highways and Ramps':'Road;Car;Bridge;Traffic light;Road maintenance',
 'Rails and Depots':'Train;Electric train;Rail tracks;Freight rail;Rail bridge',
 'Miscellaneous Transport':'Bus;Taxi;Bicycle;Public transport hub;Space shuttle;Space launch pad',
 'Airport':'Airport terminal;Airplane;Runway;Airport control tower;Airport radar',
 'Water Transport':'Ship;Cargo ship;Ferry terminal;Sailboat;Marina services'},
'Utilities':{
 'Power Systems':'Power;Power pylon;Solar panels;Wind turbine;Nuclear power plant',
 'Water Systems':'Water drop;Water tower;Water pumping station;Dam;Water treatment',
 'Sanitation Systems':'Waste bin;Recycling;Waste collection;Landfill;Wastewater plant'},
'Civic':{
 'Police':'Police shield;Police station;Police headquarters;Police helicopter base',
 'Fire':'Fire station;Fire department;Fire hydrant;Fire aircraft',
 'Educational':'School;Graduation cap;University campus;Public library',
 'Hospitals and Clinics':'Hospital;Emergency clinic;Medical cross;Research hospital',
 'Landmarks':'Monument;City hall;Museum;Landmark star;Commercial tower',
 'Rewards':'Landmark star;Monument statue;Civic hall;Heritage landmark',
 'Parks':'Ferris wheel;Park trees;Playground;Fountain;Sports centre'}
}
with open('assets/mainmenu_list-csv.csv',encoding='utf-8-sig',newline='') as f:
 rows=list(csv.DictReader(f))
menus={}
for row in rows:
 m=row['Main Menu/Template Layer'];s=row['Submenus']
 menus.setdefault(m,[]).append(s)
assert set(menus)==set(suggestions)
out=['typedef struct {const W *name;int count;int icons[10];} Sub;',
     'typedef struct {const W *name;int ring;const Sub *subs;int count;} Menu;']
ws=lambda s:'L'+json.dumps(s,ensure_ascii=True)
for i,(m,subs) in enumerate(menus.items()):
 entries=[]
 for s in subs:
  ids=[lookup[x.strip().lower()] for x in suggestions[m][s].split(';')]
  entries.append('{'+ws(s)+','+str(len(ids))+',{'+','.join(map(str,ids))+'}}')
 out.append('static const Sub sub%d[]={%s};'%(i,','.join(entries)))
out.append('static const Menu menus[]={')
for i,m in enumerate(menus):
 out.append('{%s,%d,sub%d,sizeof(sub%d)/sizeof(Sub)},'%(ws(m),i,i,i))
out.append('};')
Path('app/src/catalog.h').write_text('\n'.join(out)+'\n')
print(f'{len(menus)} menus, {len(rows)} submenus, {len(names)} icons')
