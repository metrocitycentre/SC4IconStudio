from PIL import Image,ImageDraw,ImageFilter,ImageChops
import math
S=8
names=[]
sprites=[]
def start(name):
 global im,d
 names.append(name); im=Image.new('L',(44*S,44*S)); d=ImageDraw.Draw(im)
def xy(p):return [(round(x*S),round(y*S)) for x,y in p]
def poly(p,v=255):d.polygon(xy(p),fill=v)
def rect(x,y,X,Y,v=255):d.rectangle(tuple(round(t*S) for t in (x,y,X,Y)),fill=v)
def circ(x,y,r,v=255):d.ellipse(tuple(round(t*S) for t in (x-r,y-r,x+r,y+r)),fill=v)
def line(p,w=1.7,v=255):d.line(xy(p),fill=v,width=round(w*S),joint='curve')
def arc(x,y,r,a,b,w=1.6,v=255):d.arc(tuple(round(t*S) for t in (x-r,y-r,x+r,y+r)),a,b,fill=v,width=round(w*S))
def finish():
 global im
 clip=Image.new('L',im.size); ImageDraw.Draw(clip).ellipse((7.5*S,7.5*S,36.5*S,36.5*S),fill=255)
 fg=ImageChops.multiply(im,clip)
 sh=Image.new('L',im.size);sh.paste(fg,(round(1.2*S),round(1.5*S)))
 sh=ImageChops.multiply(sh.filter(ImageFilter.GaussianBlur(.65*S)),clip).point(lambda x:round(x*.72))
 fg=fg.resize((44,44),Image.Resampling.LANCZOS); sh=sh.resize((44,44),Image.Resampling.LANCZOS)
 sprites.append(bytes(v for pair in zip(fg.tobytes(),sh.tobytes()) for v in pair))
def wheel():
 for i in range(8):
  a=math.pi*i/4;x=22+9*math.cos(a);y=19+9*math.sin(a)
  line([(22,19),(x,y)],1);rect(x-1.4,y,x+1.4,y+2)
 arc(22,19,9,0,360,1.5);line([(16,34),(22,19),(28,34)],1.8);line([(15,34),(29,34)]);circ(22,19,1.6)
def shuttle():
 poly([(19,8),(21,13),(21,33),(17,33),(17,13)])
 poly([(14,15),(15.5,19),(15.5,33),(12.5,33),(12.5,19)])
 poly([(24.5,13),(26,17),(26.5,23),(31,29),(31,32),(26,30),(26,34),(22.5,34),(22,21),(23,16)])
 rect(23,17,25.5,18,0)
def tree(x=22,y=21):
 poly([(x,y-12),(x+6,y-3),(x+3,y-3),(x+8,y+5),(x+2,y+5),(x+2,y+11),(x-2,y+11),(x-2,y+5),(x-8,y+5),(x-3,y-3),(x-6,y-3)])
def building(x=13,y=12,w=18,h=21):
 rect(x,y,x+w,y+h)
 for xx in range(x+3,x+w-1,4):
  for yy in range(y+3,y+h-2,4):rect(xx,yy,xx+1.6,yy+2,0)
def house():
 poly([(9,20),(22,9),(35,20),(32,20),(32,33),(12,33),(12,20)])
 rect(20,25,24,33,0);rect(15,21,18,24,0);rect(26,21,29,24,0)
def car():
 poly([(10,24),(13,22),(17,16),(27,16),(31,22),(34,24),(34,29),(10,29)])
 poly([(17,22),(19,18),(25,18),(28,22)],0);circ(15,29,2.7);circ(29,29,2.7)
def plane():
 poly([(22,9),(24,13),(24,20),(34,26),(34,29),(24,25),(24,31),(28,34),(22,32),(16,34),(20,31),(20,25),(10,29),(10,26),(20,20),(20,13)])
def train():
 d.rounded_rectangle((14*S,10*S,30*S,30*S),radius=4*S,fill=255);rect(17,15,27,22,0);circ(18,26,1.3,0);circ(26,26,1.3,0);line([(17,29),(13,35)]);line([(27,29),(31,35)]);line([(15,33),(29,33)],1)
def ship():
 poly([(9,25),(35,25),(31,32),(14,32)]);rect(15,17,29,24);rect(19,12,25,17);rect(18,19,21,21,0);rect(24,19,27,21,0);line([(11,35),(16,34),(21,35),(26,34),(32,35)],1)
def bolt():poly([(24,8),(12,24),(21,24),(19,35),(33,18),(24,18)])
def book():
 poly([(10,14),(16,13),(22,16),(28,13),(34,14),(34,30),(28,29),(22,32),(16,29),(10,30)])
 line([(22,17),(22,29)],1.2,0)
def cross():rect(19,10,25,34);rect(10,19,34,25)
def ball():
 circ(22,22,11);arc(22,22,8,70,250,1,0);line([(12,21),(32,21)],1,0)
def tower():
 poly([(22,9),(25,19),(29,34),(26,34),(22,22),(18,34),(15,34),(19,19)])
 line([(17,28),(27,28)],1.4);arc(22,17,8,210,330,1.3);arc(22,17,12,220,320,1.3)
def factory():
 poly([(10,33),(10,21),(18,16),(18,22),(26,17),(26,22),(30,20),(30,11),(34,11),(34,33)])
 for x in [14,20,26]:rect(x,26,x+3,29,0)
def fountain():
 arc(22,26,11,0,180,2.5);line([(22,27),(22,14)]);arc(17,19,5,180,355,1.5);arc(27,19,5,185,360,1.5);line([(15,34),(29,34)],2)
def bridge():
 line([(10,27),(34,27)],2.5);line([(15,32),(15,15)]);line([(29,32),(29,15)]);line([(10,23),(15,16),(22,23),(29,16),(34,23)],1.4)
def stadium():
 d.ellipse((9*S,15*S,35*S,31*S),fill=255);d.ellipse((13*S,17*S,31*S,25*S),fill=0);line([(13,29),(13,32),(31,32),(31,29)],2)
def star():
 p=[]
 for i in range(10):
  a=-math.pi/2+i*math.pi/5;r=13 if i%2==0 else 5.5;p.append((22+r*math.cos(a),22+r*math.sin(a)))
 poly(p)
def parking():
 rect(12,10,32,34);rect(15,13,29,31,0);rect(18,15,20,29);rect(19,15,26,23);rect(20,18,24,20,0)
def hospital():building(12,14,20,19);rect(17,10,27,22);rect(21,12,23,20,0);rect(18,15,26,17,0)
def school():building(11,18,22,15);poly([(10,18),(22,9),(34,18)]);circ(22,16,2,0)
def shield():
 poly([(11,13),(22,9),(33,13),(32,24),(28,30),(22,34),(16,30),(12,24)]);circ(22,20,4,0)
def flame():
 poly([(22,8),(26,17),(29,15),(33,23),(31,29),(26,34),(17,33),(12,28),(12,22),(17,15),(17,23)])
 poly([(23,22),(27,28),(24,32),(20,32),(18,28)],0)
def water():
 poly([(22,9),(31,22),(32,27),(29,32),(24,34),(19,34),(13,30),(12,25),(15,19)])
 arc(22,25,7,15,100,1.5,0)
def treepark():tree(19,21);tree(29,25)
def office():building(12,10,20,23)
def shop():
 rect(12,19,32,33);poly([(10,18),(14,11),(30,11),(34,18),(34,21),(10,21)]);rect(15,24,22,29,0);rect(25,24,29,33,0)
def wind():
 line([(22,20),(20,34),(24,34),(22,20)],1.8);circ(22,19,2)
 for a in [0,2.094,4.189]:
  poly([(22,19),(22+12*math.cos(a),19+12*math.sin(a)),(22+5*math.cos(a+.6),19+5*math.sin(a+.6))])
def solar():
 poly([(14,14),(34,14),(30,27),(10,27)]);line([(21,27),(21,34)]);line([(15,34),(27,34)])
 for x in [19,25,31]:line([(x,15),(x-4,26)],1,0)
 line([(12,21),(32,21)],1,0)
def golf():line([(17,32),(17,10)]);poly([(17,10),(31,15),(17,20)]);d.ellipse((11*S,30*S,29*S,35*S),fill=255)
def bench():
 for y in [15,19,24]:rect(11,y,33,y+2)
 line([(15,26),(14,33)]);line([(29,26),(30,33)]);line([(15,15),(15,24)]);line([(29,15),(29,24)])
def museum():
 poly([(9,17),(22,9),(35,17)]);rect(10,18,34,20);rect(10,31,34,34)
 for x in [13,19,25,31]:rect(x,20,x+2,30)
def hospitalcross():cross()
def signal():
 rect(17,9,27,30);rect(20,30,24,35)
 for y in [13,19,25]:circ(22,y,2,0)
def bus():
 d.rounded_rectangle((11*S,12*S,33*S,30*S),radius=3*S,fill=255)
 rect(14,15,30,21,0);circ(16,30,2.5);circ(28,30,2.5)
def leaf():
 poly([(11,31),(12,20),(19,13),(33,10),(31,23),(24,30),(15,32)])
 line([(13,31),(27,17)],1.5,0)
def mountain():
 poly([(9,31),(19,13),(24,22),(28,16),(35,31)]);poly([(16,20),(19,15),(22,21),(19,19)],0)
def camera():
 rect(11,16,33,30);rect(16,12,25,16);circ(22,23,5,0);circ(22,23,2)
def music():
 poly([(18,13),(31,10),(31,27),(28,27),(28,16),(21,18),(21,30),(18,30)])
 d.ellipse((12*S,27*S,21*S,33*S),fill=255);d.ellipse((22*S,24*S,31*S,30*S),fill=255)
def stadiumball():stadium()
def flamefire():flame()
def busstop():bus()
def road():
 poly([(15,10),(20,10),(15,34),(9,34)]);poly([(24,10),(29,10),(35,34),(29,34)])
 for y in [12,18,24,30]:rect(21,y,23,y+3)
def rail():
 line([(16,10),(14,34)]);line([(28,10),(30,34)])
 for y in [13,18,23,28,33]:line([(14,y),(30,y)],1.6)
def port():
 circ(22,13,3);circ(22,13,1.3,0);line([(22,16),(22,32)]);line([(15,20),(29,20)]);arc(22,22,10,0,180,2.4)
def recycle():
 for a in [0,2*math.pi/3,4*math.pi/3]:
  def rot(x,y):return (22+x*math.cos(a)-y*math.sin(a),22+x*math.sin(a)+y*math.cos(a))
  poly([rot(-10,-3),rot(-5,-11),rot(0,-11),rot(5,-5),rot(8,-7),rot(7,1),rot(-1,-2),rot(2,-4),rot(-3,-8),rot(-7,-1)])
def schoolbook():book()
def library():museum()
def courthouse():museum()
def fuel():
 rect(13,12,25,33);rect(16,15,22,21,0);line([(25,19),(29,20),(29,28),(32,28),(32,17),(29,14)],2);line([(11,34),(27,34)])
def antenna():tower()
def sail():
 poly([(21,10),(21,27),(11,27)]);poly([(24,14),(33,27),(24,27)]);poly([(9,29),(35,29),(30,33),(15,33)])
def bridgework():bridge()
def trainrail():train()
def power():bolt()
def sport():ball()
def officebuilding():office()
def waterdrop():water()
def parkinglot():parking()
def museumhall():museum()
def factoryworks():factory()
def skyscraper():building(15,9,14,25)
def warehouse():
 poly([(10,19),(22,11),(34,19),(34,33),(10,33)]);rect(16,22,28,33,0)
 for y in [24,27,30]:line([(16,y),(28,y)],1)
def picnic():bench()
def playground():
 line([(12,33),(17,12),(27,12),(32,33)],2);line([(20,13),(20,25)]);line([(25,13),(25,25)]);line([(19,26),(26,26)],2)
def airport():plane()
def ferry():ship()
def railstation():train()
def hospitalcross2():cross()
def monument():
 poly([(18,29),(20,12),(24,12),(26,29)]);poly([(20,12),(22,8),(24,12)]);rect(14,29,30,32);rect(12,32,32,34)
def court():
 line([(22,11),(22,31)],2);line([(14,16),(30,16)]);line([(15,16),(11,25),(19,25),(15,16)],1.3);line([(29,16),(25,25),(33,25),(29,16)],1.3);line([(16,33),(28,33)],2)
def garbage():
 rect(15,16,29,33);rect(12,13,32,15);rect(18,10,26,12);line([(19,19),(19,29)],1,0);line([(25,19),(25,29)],1,0)
def railcar():train()
def truck():
 rect(10,16,25,29);poly([(25,20),(30,20),(34,25),(34,29),(25,29)]);rect(27,21,30,24,0);circ(15,30,3);circ(29,30,3)
def runway():
 poly([(15,10),(29,10),(34,34),(10,34)])
 for y in [13,19,25,31]:rect(21,y,23,y+2,0)
def schoolbus():bus()
def taxi():car()
items=[('Ferris wheel',wheel),('Space shuttle',shuttle),('Tree',tree),('Park trees',treepark),('House',house),('Office building',office),('Shop',shop),('Apartment tower',skyscraper),('Factory',factory),('Warehouse',warehouse),('Car',car),('Parking',parking),('Airplane',plane),('Runway',runway),('Train',train),('Bus',bus),('Ship',ship),('Anchor',port),('Sailboat',sail),('Road',road),('Rail tracks',rail),('Bridge',bridge),('Traffic light',signal),('Truck',truck),('Power',bolt),('Wind turbine',wind),('Solar panels',solar),('Water drop',water),('Recycling',recycle),('Fuel station',fuel),('Radio tower',tower),('Tree leaf',leaf),('Mountain',mountain),('Fountain',fountain),('Golf',golf),('Bench',bench),('Playground',playground),('Stadium',stadium),('Sports ball',ball),('Library book',book),('Museum',museum),('School',school),('Hospital',hospital),('Medical cross',cross),('Police shield',shield),('Fire flame',flame),('Courthouse',court),('Monument',monument),('Landmark star',star),('Camera',camera),('Music',music),('Waste bin',garbage)]
exec(open('work/extras.py').read())
exec(open('work/moreicons.py').read())
for name,fn in items:
 start(name);fn();finish()
with open('app/src/sprites.h','w') as f:
 f.write('static const char *conceptNames[]={'+','.join('"'+n+'"' for n in names)+'};\n')
 f.write('static const unsigned char sprites[][3872]={\n')
 for s in sprites:
  f.write('{')
  for i in range(0,len(s),64):f.write(','.join(map(str,s[i:i+64]))+',\n')
  f.write('},\n')
 f.write('};\n')
print(len(names))
