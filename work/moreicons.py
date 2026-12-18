# Additional wayfinding symbols and composite pictograms.
def pathicon():
 line([(12,34),(20,27),(25,21),(24,15),(29,10)],3)
def pond():
 d.ellipse((10*S,24*S,34*S,33*S),fill=255);d.ellipse((14*S,26*S,30*S,30*S),fill=0)
 line([(17,25),(15,16),(12,13)],1.5);line([(18,25),(21,17)],1.5)
def lamp():
 line([(18,34),(18,15),(23,10),(29,10)],2);rect(25,10,33,14);line([(26,17),(24,21)],1);line([(31,17),(33,21)],1)
def picnic_table():
 line([(11,22),(33,22)],2.5);line([(15,30),(29,30)],2);line([(17,22),(13,34)],2);line([(27,22),(31,34)],2)
def tennis():
 rect(11,13,33,31);rect(13,15,31,29,0);line([(22,14),(22,30)],1);line([(13,22),(31,22)],1)
def basketball():
 circ_outline(22,22,11,2);line([(11,22),(33,22)],1.5);line([(22,11),(22,33)],1.5);arc(13,22,8,285,75,1.4);arc(31,22,8,105,255,1.4)
def soccer():
 circ_outline(22,22,11,2);poly([(22,17),(27,20),(25,25),(19,25),(17,20)])
 for a in [0,1.2566,2.5133,3.77,5.0265]:line([(22+5*math.cos(a),22+5*math.sin(a)),(22+10*math.cos(a),22+10*math.sin(a))],1.6)
def runwayplane():runway();plane_badge()
def plane_badge():pass
def hydrant2():firehydrant()
def substation():
 line([(13,34),(18,12),(26,12),(31,34)],2);line([(15,19),(29,19)]);line([(15,27),(29,27)]);line([(18,19),(28,27),(16,27),(26,19)],1)
def turbinewater():dam()
def kiosk():shop();rect(16,12,28,15,0)
def monument2():monument();circ(22,9,2)
def arch():
 rect(11,14,33,34);circ(22,14,11);rect(16,23,28,34,0);circ(22,23,6,0)
def portcrane():crane()
def jetway():bridge()
newpairs=[
 ('Park path',pathicon),('Pond and reeds',pond),('Street lamp',lamp),('Picnic table',picnic_table),
 ('Tennis court',tennis),('Basketball',basketball),('Soccer ball',soccer),('Power pylon',substation),
 ('Park arch',arch),('Kiosk',kiosk),('Monument statue',monument2)]
items.extend(newpairs)
more=[
 ('Waterfront park',treepark,ship),('Dog park',treepark,star),('Botanical garden',treepark,leaf),
 ('Rose garden',treepark,star),('Nature trail',pathicon,tree),('Forest reserve',treepark,mountain),
 ('Children play area',playground,star),('Water playground',playground,water),('Splash pad',fountain,water),
 ('Formal plaza',fountain,monument),('Memorial plaza',arch,monument),('Park lighting',treepark,lamp),
 ('Pedestrian path',pathicon,bridge),('Cycle path',pathicon,bicycle),('Roundabout planting',road,tree),
 ('Baseball grounds',stadium,ball),('Soccer grounds',stadium,soccer),('Tennis grounds',stadium,tennis),
 ('Basketball court',tennis,basketball),('Aquatic centre',building,water),('Skate park',treepark,road),
 ('Amusement arcade',wheel,star),('Water park',wheel,water),('Fairground lights',wheel,lamp),
 ('Airport terminal lights',building,lamp),('Airport cargo terminal',warehouse,plane),
 ('Airport hotel',bed,plane),('Airport radar',radar,plane),('Space launch pad',shuttle,road),
 ('Helipad',runway,plane),('Air museum',museum,plane),('Ferry harbour',ship,port),
 ('Marina services',sail,fuel),('Container terminal',container,crane),('Canal lock',dam,ship),
 ('Seawall',bridge,water),('Freight depot',warehouse,train),('Bus interchange',bus,train),
 ('Tram stop',train, lamp),('Cycle parking',parking,bicycle),('Park and ride',parking,bus),
 ('Road lighting',road,lamp),('Road maintenance',truck,road),('Rail crossing',rail,signal),
 ('Geothermal power',factory,bolt),('Hydroelectric station',factory,dam),('Power substation',substation,bolt),
 ('Battery storage',warehouse,bolt),('Water pumping station',building,water),('Sewage works',factory,water),
 ('Desalination plant',factory,water),('Waste collection',truck,garbage),('Landfill',mountain,garbage),
 ('Community centre',building,tree),('Art gallery',museum,star),('Performing arts centre',theatre,music),
 ('Convention centre',building,star),('Sports arena',stadium,lights if 'lights' in globals() else stadiumlight),
 ('University campus',school,graduation),('Public library',building,book),('Science museum',museum,microscope),
 ('Research hospital',hospital,microscope),('Emergency clinic',hospital,cross),('Fire lookout',tower,flame),
 ('Police headquarters',building,shield),('City hall',museum,clock),('Heritage landmark',monument,star),
 ('Television studio lot',warehouse,camera2),('Broadcast tower site',tower,building),
 ('Agricultural farm',house,grain),('Farm greenhouse',greenhouse,grain),('Commercial tower',skyscraper,shop),
 ('Apartment parking',skyscraper,parking),('Industrial warehouse',warehouse,factory),
 ('Waterfront restaurant',restaurant,water),('Electric charging',fuel,bolt),('Snow depot',warehouse,snow),
 ('Solar transit stop',bus,solar),('Public transport hub',train,bus),('Accessible station',train,wheelchair)
]
items.extend((name,lambda a=a,b=b:badge(a,b)) for name,a,b in more)
