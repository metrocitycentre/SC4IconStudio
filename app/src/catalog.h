typedef struct {const W *name;int count;int icons[10];} Sub;
typedef struct {const W *name;int ring;const Sub *subs;int count;} Menu;
static const Sub sub0[]={{L"Terrain",4,{32,143,82,144}},{L"Flora",5,{2,3,79,156,159}},{L"Fauna",3,{155,31,158}},{L"Custom",4,{3,33,133,142}}};
static const Sub sub1[]={{L"Residential",3,{4,7,62}},{L"Commercial",4,{5,6,225,96}},{L"Industrial",3,{8,9,227}}};
static const Sub sub2[]={{L"Roads",5,{19,10,22,196,21}},{L"Highways and Ramps",5,{19,10,21,22,196}},{L"Rails and Depots",5,{14,84,20,125,139}},{L"Miscellaneous Transport",6,{15,88,89,232,1,182}},{L"Airport",5,{140,12,13,83,181}},{L"Water Transport",5,{16,85,123,18,186}}};
static const Sub sub3[]={{L"Power Systems",5,{24,150,26,25,130}},{L"Water Systems",5,{27,81,202,82,108}},{L"Sanitation Systems",5,{51,28,205,206,128}}};
static const Sub sub4[]={{L"Police",4,{44,111,218,112}},{L"Fire",4,{57,110,80,99}},{L"Educational",4,{41,66,212,213}},{L"Hospitals and Clinics",4,{42,216,43,215}},{L"Landmarks",5,{47,219,40,48,225}},{L"Rewards",4,{48,153,100,220}},{L"Parks",5,{0,3,36,33,135}}};
static const Menu menus[]={
{L"Landscape",0,sub0,sizeof(sub0)/sizeof(Sub)},
{L"Zoning",1,sub1,sizeof(sub1)/sizeof(Sub)},
{L"Transportation",2,sub2,sizeof(sub2)/sizeof(Sub)},
{L"Utilities",3,sub3,sizeof(sub3)/sizeof(Sub)},
{L"Civic",4,sub4,sizeof(sub4)/sizeof(Sub)},
};
