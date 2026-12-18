def circ_outline(x,y,r,w=1.7):
 arc(x,y,r,0,360,w)
def windows(x,y,w,h):
 for a in range(x,x+w,4):
  for b in range(y,y+h,4):rect(a,b,a+2,b+2,0)
def church():
 house();rect(19,9,25,19);poly([(18,10),(22,5),(26,10)]);line([(22,4),(22,8)],1);line([(20,6),(24,6)],1)
def stadiumlight():
 stadium();line([(13,17),(12,10)],1.4);rect(9,9,15,12);line([(31,17),(32,10)],1.4);rect(29,9,35,12)
def hospitalbuilding():
 building(13,13,18,20);rect(18,9,26,17);rect(21,10,23,16,0);rect(19,12,25,14,0)
def lighthouse():
 poly([(17,17),(27,17),(30,34),(14,34)]);rect(17,12,27,17);poly([(15,12),(22,8),(29,12)]);rect(20,13,24,16,0);line([(17,24),(27,21)],2,0)
def camera2():
 rect(10,15,31,29);poly([(31,19),(35,16),(35,29),(31,25)]);circ(19,22,4,0);circ(19,22,2);rect(15,11,25,14)
def firehouse():
 building(11,16,22,17);poly([(10,16),(22,9),(34,16)]);rect(17,24,27,33,0)
def busgarage():
 warehouse();rect(16,23,28,31,0);line([(17,27),(27,27)],1)
def radar():
 line([(22,24),(22,34)],2);line([(15,34),(29,34)],2);arc(22,19,9,15,165,2);line([(14,17),(30,17)],2);line([(22,17),(26,11)],1.5);circ(27,10,2)
def crane():
 line([(16,34),(16,11),(32,16),(16,16),(11,19),(32,16)],1.7);line([(28,17),(28,26)],1.3);arc(29,26,2,0,180,1.4)
def excavator():
 rect(12,28,29,33);rect(15,21,23,28);rect(17,23,21,26,0);line([(23,24),(28,14),(32,21)],2.6);poly([(30,22),(35,20),(34,26),(30,26)])
def solarhouse():house();poly([(13,18),(22,10),(31,18)]);line([(18,16),(25,16)],1,0)
def bridge2():bridge();line([(10,31),(34,31)],1)
def clock():
 circ_outline(22,22,12,2);line([(22,13),(22,22),(28,25)],2)
def microscope():
 line([(15,33),(30,33)],2.5);line([(23,31),(28,25),(25,19)],2);poly([(15,17),(22,9),(26,13),(19,21)]);line([(13,24),(22,24)],2)
def graduation():
 poly([(9,18),(22,11),(35,18),(22,25)]);poly([(14,22),(22,27),(30,22),(30,29),(22,33),(14,29)]);line([(33,19),(33,29)],1.4)
def theatre():
 poly([(11,13),(22,16),(21,26),(17,31),(12,26)]);circ(15,19,1.3,0);circ(19,20,1.3,0);arc(17,23,3,5,160,1,0)
 poly([(23,15),(34,12),(33,25),(29,30),(24,26)]);circ(26,19,1.2,0);circ(30,18,1.2,0);arc(29,25,3,190,350,1,0)
def restaurant():
 line([(14,10),(14,19),(18,21),(18,34)],2);line([(18,10),(18,20)],1.5);line([(11,10),(11,18),(15,21)],1.4);poly([(29,10),(25,15),(25,23),(29,23),(29,34),(31,34),(31,10)])
def coffee():
 rect(12,16,28,28);arc(29,21,5,270,90,2);line([(11,31),(31,31)],2);line([(16,13),(15,10),(17,8)],1.3);line([(23,13),(22,10),(24,8)],1.3)
def bed():
 line([(11,15),(11,33)],2);rect(12,22,33,29);line([(33,21),(33,33)],2);circ(16,19,3);rect(20,18,31,22)
def cinema():
 rect(11,14,33,30);rect(12,16,32,19,0);line([(14,10),(31,13)],3)
 for x in range(15,32,5):line([(x,10),(x-2,14)],1.2,0)
def camera_rec():
 camera2();circ(30,11,2)
def mail():
 rect(10,15,34,30);line([(11,17),(22,25),(33,17)],1.6,0)
def phone():
 poly([(12,10),(17,9),(21,16),(17,20),(23,27),(27,23),(34,27),(32,33),(27,34),(17,28),(11,18)])
def antenna2():tower()
def clocktower():
 building(15,17,14,17);poly([(14,17),(22,8),(30,17)]);circ(22,20,3,0);line([(22,18),(22,20),(24,21)],1)
def greenhouse():
 poly([(10,21),(22,10),(34,21),(34,33),(10,33)]);poly([(13,21),(22,13),(31,21)],0);rect(13,23,31,30,0);line([(22,22),(22,32)],1.5);line([(17,22),(17,31)],1.5);line([(27,22),(27,31)],1.5)
def windmill():
 line([(22,18),(18,34),(26,34),(22,18)],2)
 for a in [0,1.5708,3.1416,4.7124]:
  poly([(22,18),(22+11*math.cos(a),18+11*math.sin(a)),(22+10*math.cos(a+.35),18+10*math.sin(a+.35))])
def leaf2():
 leaf();line([(17,27),(16,21)],1,0);line([(21,23),(27,24)],1,0)
def firehydrant():
 rect(16,17,28,32);circ(22,16,6);rect(13,20,31,25);rect(14,31,30,34);rect(19,21,25,24,0)
def water_tower():
 circ(22,15,9);rect(13,14,31,20);line([(16,21),(13,34)],2);line([(28,21),(31,34)],2);line([(15,29),(29,29)],1.4)
def dam():
 poly([(13,12),(23,12),(29,32),(10,32)]);line([(27,19),(34,19)],1.5);line([(29,24),(35,24)],1.5);line([(30,29),(35,29)],1.5)
def airport_tower():
 poly([(18,19),(26,19),(24,34),(20,34)]);poly([(13,12),(31,12),(28,19),(16,19)]);rect(17,14,27,16,0)
def train2():
 train();line([(18,9),(26,9)],1.5);line([(19,9),(22,6),(25,9)],1.2)
def ship2():
 ship();line([(11,24),(33,24)],1.5,0);line([(20,12),(20,8)],1.5)
def cargo():
 rect(10,17,24,29);poly([(24,20),(29,20),(34,25),(34,29),(24,29)]);rect(27,22,30,25,0);circ(15,30,3);circ(29,30,3)
 for x in [13,17,21]:line([(x,19),(x,26)],1,0)
def container():
 rect(10,15,34,30)
 for x in [14,18,22,26,30]:line([(x,17),(x,28)],1,0)
def taxi2():car();rect(19,12,25,15)
def bicycle():
 circ_outline(14,27,5,1.7);circ_outline(30,27,5,1.7);line([(14,27),(20,18),(24,27),(14,27),(27,19),(30,27)],1.5);line([(24,16),(28,16),(27,19)],1.5);line([(17,17),(22,17)],1.5)
def wheelchair():
 circ(23,11,3);line([(21,16),(21,23),(29,23),(33,29)],2.3);arc(18,26,8,10,280,2)
def snow():
 for a in [0,math.pi/3,2*math.pi/3]:
  x=10*math.cos(a);y=10*math.sin(a);line([(22-x,22-y),(22+x,22+y)],2)
def sun():
 circ(22,22,6)
 for i in range(8):
  a=i*math.pi/4;line([(22+8*math.cos(a),22+8*math.sin(a)),(22+12*math.cos(a),22+12*math.sin(a))],1.5)
def moon():
 circ(22,22,11);circ(27,17,9,0)
def cloud():
 circ(17,22,6);circ(23,18,8);circ(29,23,5);rect(13,22,33,28)
def grain():
 line([(16,34),(26,10)],2)
 for i in range(4):
  x=18+i*2;y=29-i*5;poly([(x,y),(x-5,y-4),(x-4,y-7),(x+1,y-3)]);poly([(x,y),(x+6,y-2),(x+7,y-5),(x+2,y-3)])
def market():shop();line([(12,21),(32,21)],1.2,0)
def hospitalbed():
 line([(10,17),(10,32)],2);rect(12,23,34,28);circ(16,20,3);line([(34,24),(34,32)],2)
def data():
 for y in [11,19,27]:
  rect(13,y,31,y+6);circ(17,y+3,1.4,0);line([(21,y+3),(28,y+3)],1,0)
def fireplane():plane();circ(22,22,2,0)
def courthouse2():museum();line([(22,11),(22,15)],1.4)
def badge(base,mark):
 global im,d
 baseim=Image.new('L',im.size); oldim,oldd=im,d
 im=baseim;d=ImageDraw.Draw(im);base()
 markim=Image.new('L',im.size);im=markim;d=ImageDraw.Draw(im);mark()
 im=oldim;d=oldd
 baseim=baseim.resize((44*S,44*S),Image.Resampling.LANCZOS)
 im.paste(baseim)
 circ(30,29,6.5,0)
 box=(round(23*S),round(22*S),round(37*S),round(36*S))
 small=markim.crop((7*S,7*S,37*S,37*S)).resize((14*S,14*S),Image.Resampling.LANCZOS)
 im.paste(small,box[:2],small)
extra=[('Church',church),('Stadium lights',stadiumlight),('Hospital building',hospitalbuilding),('Lighthouse',lighthouse),('Movie camera',camera2),('Fire station',firehouse),('Bus depot',busgarage),('Radar dish',radar),('Construction crane',crane),('Excavator',excavator),('Solar house',solarhouse),('Suspension bridge',bridge2),('Clock',clock),('Science microscope',microscope),('Graduation cap',graduation),('Theatre masks',theatre),('Restaurant',restaurant),('Coffee shop',coffee),('Hotel bed',bed),('Cinema',cinema),('News camera',camera_rec),('Post office',mail),('Telephone',phone),('Broadcast antenna',antenna2),('Clock tower',clocktower),('Greenhouse',greenhouse),('Windmill',windmill),('Botanical leaf',leaf2),('Fire hydrant',firehydrant),('Water tower',water_tower),('Dam',dam),('Airport control tower',airport_tower),('Electric train',train2),('Cargo ship',ship2),('Delivery truck',cargo),('Shipping container',container),('Taxi',taxi2),('Bicycle',bicycle),('Accessible access',wheelchair),('Snowflake',snow),('Sun',sun),('Moon',moon),('Cloud',cloud),('Agriculture wheat',grain),('Market stall',market),('Hospital bed',hospitalbed),('Server rack',data),('Fire aircraft',fireplane),('Civic hall',courthouse2)]
combos=[('Electric car',car,bolt),('Electric bus',bus,bolt),('Electric train station',train,bolt),('Electric aircraft',plane,bolt),('Solar office',office,solar),('Solar park',treepark,sun),('Wind farm',wind,tree),('Water treatment',factory,water),('Water utility',building,water),('Fire department',firehouse,flame),('Police station',building,shield),('Police helicopter base',tower,shield),('Medical school',school,cross),('Medical research',microscope,cross),('Library building',building,book),('Music venue',stadium,music),('Outdoor cinema',treepark,cinema),('Museum grounds',museum,tree),('Airport parking',parking,plane),('Rail parking',parking,train),('Bicycle parking',parking,bicycle),('Accessible parking',parking,wheelchair),('Ferry terminal',building,ship),('Cargo airport',plane,container),('Freight rail',train,container),('Recycling truck',truck,recycle),('Recycling centre',factory,recycle),('Wastewater plant',factory,water),('Fossil power plant',factory,flame),('Nuclear power plant',factory,bolt),('Television studio',building,camera),('Radio station',building,tower),('Public garden',treepark,fountain),('Golf clubhouse',house,golf),('Sports centre',building,ball),('Playground park',tree,playground),('School bus',bus,book),('Food market',shop,grain),('Rail bridge',bridge,train),('Airport terminal',building,plane),('Emergency hospital',hospital,flame),('Harbour park',treepark,anchor if 'anchor' in globals() else port)]
extra.extend((name,lambda a=a,b=b:badge(a,b)) for name,a,b in combos)
items.extend(extra)
