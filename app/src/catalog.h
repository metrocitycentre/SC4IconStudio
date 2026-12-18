typedef struct {const W *name;int count;int icons[10];} Sub;
typedef struct {const W *name;int ring;const Sub *subs;int count;} Menu;
static const Sub sub0[]={{L"Fairground",4,{0,175,177,176}},{L"Green Spaces",5,{3,2,156,159,155}},{L"Plazas",5,{33,163,164,151,152}},{L"Sports Grounds",5,{37,170,147,172,34}},{L"Playgrounds",4,{36,160,161,162}},{L"Paths",4,{143,166,167,158}},{L"Water Features",4,{144,33,162,154}},{L"Lighting",3,{165,145,177}},{L"Street Furniture",4,{35,146,152,145}},{L"Gardens",4,{156,157,77,3}},{L"Agriculture",3,{95,223,224}},{L"Waterfront",3,{154,144,142}}};
static const Sub sub1[]={{L"Space Transportation",4,{1,182,59,83}},{L"Terminals",4,{140,12,180,179}},{L"Runways",4,{13,12,183,178}},{L"Cargo",4,{124,179,87,86}},{L"Control & Radar",4,{83,181,59,30}},{L"Services",4,{29,119,99,180}}};
static const Sub sub2[]={{L"Streets",4,{19,10,22,196}},{L"Bridges",3,{21,63,139}},{L"Parking",4,{11,122,193,194}},{L"Traffic Control",4,{22,19,150,197}},{L"Pedestrian Routes",4,{166,143,21,90}},{L"Cycling",3,{89,167,193}},{L"Lighting",3,{195,145,150}}};
static const Sub sub3[]={{L"Bus",4,{15,58,137,191}},{L"Rail",4,{14,84,125,20}},{L"Subway",3,{14,232,233}},{L"Tram & Light Rail",3,{192,84,20}},{L"Stations",4,{232,233,120,191}},{L"Park and Ride",3,{194,120,193}},{L"Depots",3,{58,190,230}}};
static const Sub sub4[]={{L"Ports",4,{16,85,187,87}},{L"Ferries",3,{123,16,185}},{L"Marinas",4,{18,186,17,55}},{L"Canals",3,{188,82,189}},{L"Seawalls",3,{189,21,55}},{L"Freight",3,{187,85,125}}};
static const Sub sub5[]={{L"Power",4,{24,150,200,129}},{L"Renewable Energy",5,{25,26,107,199,198}},{L"Fossil Energy",3,{129,29,8}},{L"Water",4,{27,81,202,82}},{L"Waste",4,{51,28,205,206}}};
static const Sub sub6[]={{L"Fossil & Nuclear",3,{129,130,8}},{L"Solar",4,{26,62,105,106}},{L"Wind",3,{25,107,78}},{L"Hydroelectric",3,{199,82,198}},{L"Grid & Storage",3,{200,150,201}}};
static const Sub sub7[]={{L"Supply",3,{27,81,202}},{L"Treatment",4,{108,203,128,204}},{L"Reservoirs",3,{82,144,27}},{L"Pumping",3,{202,109,81}}};
static const Sub sub8[]={{L"Collection",3,{51,205,86}},{L"Recycling",3,{28,126,127}},{L"Landfills",3,{206,51,205}},{L"Treatment",3,{128,129,127}}};
static const Sub sub9[]={{L"Residential",3,{4,7,62}},{L"Commercial",4,{5,6,225,96}},{L"Industrial",3,{8,9,227}},{L"Mixed Use",3,{225,226,96}}};
static const Sub sub10[]={{L"Government",4,{46,100,219,47}},{L"Education",4,{41,66,212,213}},{L"Health",3,{42,43,216}},{L"Police",3,{44,111,218}},{L"Fire",3,{57,80,110}},{L"Community Services",3,{207,73,100}}};
static const Sub sub11[]={{L"Monuments",4,{47,153,220,151}},{L"Museums",4,{40,214,208,184}},{L"Entertainment",4,{50,71,67,209}},{L"Skyscrapers",3,{7,225,5}},{L"Broadcasting",3,{131,132,222}},{L"Cultural Venues",4,{67,116,208,71}},{L"Historic Sites",4,{55,76,52,220}},{L"Tourism",4,{70,68,48,40}}};
static const Sub sub12[]={{L"Elementary Schools",3,{41,137,113}},{L"High Schools",3,{41,66,135}},{L"Higher Education",3,{212,66,65}},{L"Libraries",3,{39,213,115}},{L"Museums",3,{40,214,208}},{L"Research",3,{114,65,98}}};
static const Sub sub13[]={{L"Hospitals",4,{42,54,97,215}},{L"Clinics",3,{43,216,113}},{L"Emergency Care",3,{141,216,97}},{L"Research",3,{114,65,215}}};
static const Sub sub14[]={{L"Police Stations",3,{44,111,218}},{L"Courts",3,{46,100,219}},{L"Operations",3,{112,44,10}}};
static const Sub sub15[]={{L"Fire Stations",3,{57,110,45}},{L"Hydrants",3,{80,81,27}},{L"Air Response",3,{99,12,83}}};
static const Menu menus[]={
{L"Parks",0,sub0,sizeof(sub0)/sizeof(Sub)},
{L"Airport",1,sub1,sizeof(sub1)/sizeof(Sub)},
{L"Roads",1,sub2,sizeof(sub2)/sizeof(Sub)},
{L"Mass Transit",1,sub3,sizeof(sub3)/sizeof(Sub)},
{L"Seaport",1,sub4,sizeof(sub4)/sizeof(Sub)},
{L"Utilities",2,sub5,sizeof(sub5)/sizeof(Sub)},
{L"Power",2,sub6,sizeof(sub6)/sizeof(Sub)},
{L"Water",2,sub7,sizeof(sub7)/sizeof(Sub)},
{L"Garbage",2,sub8,sizeof(sub8)/sizeof(Sub)},
{L"Zoning",3,sub9,sizeof(sub9)/sizeof(Sub)},
{L"Civic",4,sub10,sizeof(sub10)/sizeof(Sub)},
{L"Landmarks",4,sub11,sizeof(sub11)/sizeof(Sub)},
{L"Education",4,sub12,sizeof(sub12)/sizeof(Sub)},
{L"Health",4,sub13,sizeof(sub13)/sizeof(Sub)},
{L"Police",4,sub14,sizeof(sub14)/sizeof(Sub)},
{L"Fire",4,sub15,sizeof(sub15)/sizeof(Sub)},
};
