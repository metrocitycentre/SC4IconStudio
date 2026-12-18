import re
names=re.findall(r'"([^"]+)"',open('app/src/sprites.h').readline())
lookup={n.lower():i for i,n in enumerate(names)}
data={
'Parks':(0,'''
Fairground|Ferris wheel;Amusement arcade;Fairground lights;Water park
Green Spaces|Park trees;Tree;Botanical garden;Forest reserve;Dog park
Plazas|Fountain;Formal plaza;Memorial plaza;Park arch;Kiosk
Sports Grounds|Stadium;Soccer grounds;Tennis court;Basketball court;Golf
Playgrounds|Playground;Children play area;Water playground;Splash pad
Paths|Park path;Pedestrian path;Cycle path;Nature trail
Water Features|Pond and reeds;Fountain;Splash pad;Waterfront park
Lighting|Park lighting;Street lamp;Fairground lights
Street Furniture|Bench;Picnic table;Kiosk;Street lamp
Gardens|Botanical garden;Rose garden;Greenhouse;Park trees
Agriculture|Agriculture wheat;Agricultural farm;Farm greenhouse
Waterfront|Waterfront park;Pond and reeds;Harbour park
'''),
'Airport':(1,'''
Space Transportation|Space shuttle;Space launch pad;Radar dish;Airport control tower
Terminals|Airport terminal;Airplane;Airport hotel;Airport cargo terminal
Runways|Runway;Airplane;Helipad;Airport terminal lights
Cargo|Cargo airport;Airport cargo terminal;Shipping container;Delivery truck
Control & Radar|Airport control tower;Airport radar;Radar dish;Radio tower
Services|Fuel station;Airport parking;Fire aircraft;Airport hotel
'''),
'Roads':(1,'''
Streets|Road;Car;Traffic light;Road maintenance
Bridges|Bridge;Suspension bridge;Rail bridge
Parking|Parking;Accessible parking;Cycle parking;Park and ride
Traffic Control|Traffic light;Road;Power pylon;Rail crossing
Pedestrian Routes|Pedestrian path;Park path;Bridge;Accessible access
Cycling|Bicycle;Cycle path;Cycle parking
Lighting|Road lighting;Street lamp;Power pylon
'''),
'Mass Transit':(1,'''
Bus|Bus;Bus depot;School bus;Bus interchange
Rail|Train;Electric train;Freight rail;Rail tracks
Subway|Train;Public transport hub;Accessible station
Tram & Light Rail|Tram stop;Electric train;Rail tracks
Stations|Public transport hub;Accessible station;Rail parking;Bus interchange
Park and Ride|Park and ride;Rail parking;Cycle parking
Depots|Bus depot;Freight depot;Snow depot
'''),
'Seaport':(1,'''
Ports|Ship;Cargo ship;Container terminal;Shipping container
Ferries|Ferry terminal;Ship;Ferry harbour
Marinas|Sailboat;Marina services;Anchor;Lighthouse
Canals|Canal lock;Dam;Seawall
Seawalls|Seawall;Bridge;Lighthouse
Freight|Container terminal;Cargo ship;Freight rail
'''),
'Utilities':(2,'''
Power|Power;Power pylon;Power substation;Fossil power plant
Renewable Energy|Wind turbine;Solar panels;Wind farm;Hydroelectric station;Geothermal power
Fossil Energy|Fossil power plant;Fuel station;Factory
Water|Water drop;Water tower;Water pumping station;Dam
Waste|Waste bin;Recycling;Waste collection;Landfill
'''),
'Power':(2,'''
Fossil & Nuclear|Fossil power plant;Nuclear power plant;Factory
Solar|Solar panels;Solar house;Solar office;Solar park
Wind|Wind turbine;Wind farm;Windmill
Hydroelectric|Hydroelectric station;Dam;Geothermal power
Grid & Storage|Power substation;Power pylon;Battery storage
'''),
'Water':(2,'''
Supply|Water drop;Water tower;Water pumping station
Treatment|Water treatment;Sewage works;Wastewater plant;Desalination plant
Reservoirs|Dam;Pond and reeds;Water drop
Pumping|Water pumping station;Water utility;Water tower
'''),
'Garbage':(2,'''
Collection|Waste bin;Waste collection;Delivery truck
Recycling|Recycling;Recycling truck;Recycling centre
Landfills|Landfill;Waste bin;Waste collection
Treatment|Wastewater plant;Fossil power plant;Recycling centre
'''),
'Zoning':(3,'''
Residential|House;Apartment tower;Solar house
Commercial|Office building;Shop;Commercial tower;Market stall
Industrial|Factory;Warehouse;Industrial warehouse
Mixed Use|Commercial tower;Apartment parking;Market stall
'''),
'Civic':(4,'''
Government|Courthouse;Civic hall;City hall;Monument
Education|School;Graduation cap;University campus;Public library
Health|Hospital;Medical cross;Emergency clinic
Police|Police shield;Police station;Police headquarters
Fire|Fire station;Fire hydrant;Fire department
Community Services|Community centre;Post office;Civic hall
'''),
'Landmarks':(4,'''
Monuments|Monument;Monument statue;Heritage landmark;Park arch
Museums|Museum;Science museum;Art gallery;Air museum
Entertainment|Music;Cinema;Theatre masks;Performing arts centre
Skyscrapers|Apartment tower;Commercial tower;Office building
Broadcasting|Television studio;Radio station;Broadcast tower site
Cultural Venues|Theatre masks;Music venue;Art gallery;Cinema
Historic Sites|Lighthouse;Clock tower;Church;Heritage landmark
Tourism|Hotel bed;Restaurant;Landmark star;Museum
'''),
'Education':(4,'''
Elementary Schools|School;School bus;Medical school
High Schools|School;Graduation cap;Sports centre
Higher Education|University campus;Graduation cap;Science microscope
Libraries|Library book;Public library;Library building
Museums|Museum;Science museum;Art gallery
Research|Medical research;Science microscope;Server rack
'''),
'Health':(4,'''
Hospitals|Hospital;Hospital building;Hospital bed;Research hospital
Clinics|Medical cross;Emergency clinic;Medical school
Emergency Care|Emergency hospital;Emergency clinic;Hospital bed
Research|Medical research;Science microscope;Research hospital
'''),
'Police':(4,'''
Police Stations|Police shield;Police station;Police headquarters
Courts|Courthouse;Civic hall;City hall
Operations|Police helicopter base;Police shield;Car
'''),
'Fire':(4,'''
Fire Stations|Fire station;Fire department;Fire flame
Hydrants|Fire hydrant;Water tower;Water drop
Air Response|Fire aircraft;Airplane;Airport control tower
'''),
}
def ws(s):return 'L"'+s.replace('"','\\"')+'"'
out=['typedef struct {const W *name;int count;int icons[10];} Sub;','typedef struct {const W *name;int ring;const Sub *subs;int count;} Menu;']
for k,(name,(ring,lines)) in enumerate(data.items()):
 rows=[]
 for row in lines.strip().splitlines():
  label,icons=row.split('|');ids=[lookup[x.strip().lower()] for x in icons.split(';')]
  assert len(ids)<=10
  rows.append('{'+ws(label)+','+str(len(ids))+',{'+','.join(map(str,ids))+'}}')
 out.append('static const Sub sub%d[]={%s};'%(k,','.join(rows)))
out.append('static const Menu menus[]={')
for k,(name,(ring,_)) in enumerate(data.items()):
 out.append('{%s,%d,sub%d,sizeof(sub%d)/sizeof(Sub)},'%(ws(name),ring,k,k))
out.append('};')
open('app/src/catalog.h','w').write('\n'.join(out)+'\n')
print(len(data),'menus',sum(len(x.strip().splitlines()) for _,x in data.values()),'submenus',len(names),'icons')
