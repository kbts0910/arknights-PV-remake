"""C-023 blackout cuts and displaced overprints, in compositor order."""
faces['Industrial']=b.data.fonts.load(str(root/'assets/private/ariblk.ttf'))
faces['Book']=b.data.fonts.load(str(root/'assets/private/times.ttf'))
faces['Ledger']=b.data.fonts.load(str(root/'assets/private/arial.ttf'))
faces['Alpha']=b.data.fonts.load(str(root/'assets/private/arialbd.ttf'))
faces['Code']=b.data.fonts.load(str(root/'assets/private/Visit-Orbit.otf'))
faces['File']=b.data.fonts.load(str(root/'assets/private/Visit-File.otf'))
silver='929292'
snow='ffffff'
def exposed(name,keys,base='ffffff'):
 return glass(base,[(f,col([max(n,.04)]*3)[0]) for f,n in keys],name)
def across(label,points,y,z=0):
 p=group(label,0,y,z)
 for f,x in points:shift(p,f,x,y)
 return p
def texture_ink(label,name,opacity=1,black=False,cut=False):
 m,t,out=shader(label)
 n=image(t,'film/surfaces/'+name+'.png',node(t,'TexCoord',-1820,90).outputs['Generated'],-1510,25)
 if black:wire(t,col('000000'),out)
 else:wire(t,n.outputs[0],out)
 if cut:
  v=mathnode(t,'GREATER_THAN',n.outputs[0],.075,-790,0)
  wire(t,col('cfcfcf'),out)
  lighting(m,t,mathnode(t,'MULTIPLY',v,opacity,-500,-390))
 else:lighting(m,t,variable(t,opacity,'Opacity'))
 return m
def clipped_noise(name,p,y,w,h,pts,z):
 plate(name,0,y,w,h,texture_ink(name,'salt',pts),z,p)
def growing(name,parent,pts,line,w,ink,z):
 # The data slashes are drawn from bottom left to top right.
 (x0,y0),(x1,y1)=line
 o=group(name,x0,y0,z,parent)
 o.rotation_euler.z=-atan2(y1-y0,x1-x0)
 q=plate(name,0,-w*.5,hypot(x1-x0,y1-y0),w,ink,0,o)
 for f,t0 in pts:size(q,f,t0,1,1)
 return q
def chain(label,p,left,top):
 for j in range(13):
  x=left;y=top+26.7*j
  poly(label,[(x,y),(x+8,y-13),(x+44,y+9),(x+42,y+18),(x+51,y+24),(x+57,y+19),(x+64,y+20),(x+64,y+32),(x+61,y+34)],snow,4,p)
section('03    RH-1 archive • carbon')
grunge=texture_ink('Dragging emulsion','dry',.0039)
plate('Wet drag',-77,-291,2236,1234,grunge,-36)
rough=texture_ink('Cracked film','oxide',.007)
plate('Drag II',210,0,2340,1192,rough,-38)
dust=texture_ink('Emulsion / positive','dust',.069)
plate('Dust',-130,-30,2117,1209,dust,-32)
p=across('Navigation points',[(7017,476),(7119,233),(7202,-324),(7279,-457),(7374,-548),(7438,-675)],177,-7)
for k0,width in [(0,11),(760,8),(2440,9)]:
 group0=group('Dotted register',k0,0,0,p)
 vertices=[];faces0=[]
 for i in range(width):
  for j in range(14):
   if randomizer.random()>.46:continue
   x=i*51.4+j*.8;y=j*51.5
   first0=len(vertices)
   vertices.extend((x+u,-y+v,0) for u,v in ((0,0),(6.5,0),(6.5,6.5),(0,6.5)))
   faces0.append(tuple(range(first0,first0+4)))
 mesh('Print through',vertices,faces0,paint('353535'),group0)
# The indistinct print on the back of the specimen slides behind the heading.
p=across('Reverse print',[(7017,74),(7080,15),(7119,-33),(7200,-900)],601,-6)
card=group('Folded edge',100,72,-8,p);card.rotation_euler.z=.51
for j in range(12):
 x=randomizer.uniform(7,206);y=randomizer.uniform(-220,365)
 poly('Delamination',[(-23,y-45),(x+25,y+64),(x*.35,y+142),(-26,y+121)],gradient('Reverse fold',[(0,'000000'),(.53,randomizer.choice(['0f0f0f','242424','1c1c1c'])),(1,'191919')],0),-j*.33,card)
papertext=['Office Memorandum  /  UNITED STATES GOVERNMENT','TO                    Director, Division of Medical Science','FROM      Research and development       DATE     11/76','SUBJECT   CONFIDENTIAL     /     RHINE LAB. LLC.','        X-001           LOST  CONTACT      X-001','Ref.       0314   /   12    Photographs  C-023','A. The associated research is classified until further notice.','B. All requests require express prior authorization.','INTERNAL        HAYDN  PHARMACEUTICALS           LAB-1','    Distribution: restricted    CONTROL     NO. 023','                    RECEIVED    BY     //   04653']
for j,line0 in enumerate(papertext):
 text(line0,27+randomizer.random()*63,12+j*27,297+randomizer.random()*57,randomizer.uniform(8,14),'737373' if j%3 else 'a6a6a6',j*.03,p,'Book',shear=.223 if not j else 0)
for j in range(25):
 y=randomizer.choice([82,87,92,151,166,193,234,242])+randomizer.random()*8;x=randomizer.uniform(0,352)
 o=plate('Withheld',x,y,randomizer.uniform(41,183),randomizer.uniform(1,11),randomizer.choice(['7b7b7b','cecece','eeeeee']),2+j*.02,p)
 o.rotation_euler.z=randomizer.uniform(-.025,.03)
plate('Erase',-20,-15,449,384,texture_ink('Distress','salt',.38,True),4,p)
label0=text('ID / 76',0,147,41,10,'c4c4c4',5,p,'Book');label0.rotation_euler.z=1.51
# Contacts, foil and close-up pressure noise at two depths.
pressure=across('Cracked emulsion',[(7017,753),(7096,648),(7119,618),(7202,-34),(7279,-140),(7374,-260),(7438,-327)],31,-2)
oxide=texture_ink('Oxide','oxide',.55)
plate('Shear',0,0,392,169,oxide,0,pressure)
pressure2=across('Backlit acetate',[(7017,2464),(7202,1640),(7254,1565),(7280,1535),(7374,1465),(7420,1375),(7438,1340)],97,-3)
plate('Shear',0,0,271,207,oxide,1,pressure2)
for y in (210,353,494,635):plate('Crosshair',-229,y,864,1,'161616',2,pressure2)
for x in (-15,45,317):plate('Crosshair',x,0,1,850,'131313',2.2,pressure2)
for _ in range(18):
 x=randomizer.normalvariate(100,56);y=randomizer.normalvariate(366,58);w=randomizer.choice([1.9,1.9,3,5.9,7.5])
 o=disc('Pinhole',x,y,w,randomizer.choice(['d7d7d7','a3a3a3','6d6d6d']),2.9,pressure2,1.395,11)
 o.rotation_euler.z=randomizer.uniform(.3,1.65)
foam=across('Perforation',[(7017,1898),(7119,1786),(7202,1245),(7254,1146),(7280,1092),(7374,1006),(7420,919),(7438,882)],89,-1)
plate('Dissolved',0,0,222,539,texture_ink('Bubbles','foam',.53),0,foam)
section('04    C-023 • case numbers')
slot=across('Binding A',[(7017,855),(7022,835),(7030,816),(7046,792),(7096,720),(7119,687),(7200,49),(7202,26),(7212,3),(7254,-58),(7279,-99),(7374,-180)],144,78)
chain('Slot',slot,0,-34)
slot2=across('Binding B',[(7017,3180),(7202,2332),(7280,2230),(7374,1928),(7410,1854),(7429,1812),(7438,1794)],185,78)
chain('Slot',slot2,0,-38)
def refno(label,path,y0,vis):
 q=across(label,path,y0,88)
 code=exposed('Illuminant / file identifier',vis)
 n=text('NO.',1.7,0,61,26.4,code,0,q,'File',tracking=-1.4)
 text('C-023',0,40,172.8,39.2,code,0,q,'File',tracking=-.7)
 return q
refno('C-023 / access',[(7017,674),(7020,758),(7023,875),(7027,917),(7034,936),(7046,929),(7096,850),(7119,814),(7200,127),(7202,98),(7212,71),(7254,14),(7280,-29),(7374,-89),(7438,-222)],307,[(7017,0),(7020,6),(7023,36),(7029,69),(7033,123),(7036,220),(7039,255),(7044,255),(7046,184),(7052,255),(7058,170),(7068,255)])
refno('C-023 / circular',[(7374,1373),(7382,1329),(7410,1261),(7438,1204)],321,[(7374,0),(7379,22),(7381,117),(7384,222),(7387,255)])
# The graphite label is framed with a ruled stroke and a short moving vertical bar.
folder=across('Restriction',[(7040,946),(7096,852),(7119,814),(7200,105),(7202,73),(7212,41),(7254,-33),(7280,-77),(7374,-168),(7438,-270)],482,92)
cy=plate('Index flag',0,0,16,64,silver,0,folder)
for f,q in [(7062,.03),(7067,.54),(7071,.94),(7072,1)]:size(cy,f,1,q,1)
box=border('Restriction / keyline',15,0,262,64,'555555',1.4,0,folder)
for f,q in [(7066,.01),(7072,.24),(7076,.79),(7079,1)]:size(box,f,q,1,1)
show(box,(7066,hi))
ma=exposed('Stencil',[(7068,0),(7071,14),(7076,100),(7080,145),(7202,141)])
text('CONFIDENTIAL',29,10.3,236,22.1,ma,1,folder,'Display')
text('INTERNAL ARCHIVE',31,39.5,234,17.5,ma,1,folder,'Display')
visibility(folder,(7062,hi))
# Type in three independent parallax planes.
section('05    Interrupted headings')
def voidline(p,x,y,w,h,pts,z):
 m,t,c=shader('Static','ffffff')
 co=node(t,'TexCoord',-1705,230).outputs['Window']
 static=node(t,'TexWhiteNoise',-1430,120);wire(t,co,static.inputs[0])
 dens=mixlist(t,static.outputs['Value'],[(0,.000012),(.757,.006),(.85,.062),(.97,.239),(1,1)],-860,205)
 wire(t,dens,c)
 lighting(m,t,variable(t,pts,'Static'))
 e=m.node_tree.nodes['Emission']
 # Scale only the emission; the transmitted part still blocks the print.
 wire(m.node_tree,mathnode(m.node_tree,'MULTIPLY',e.inputs[1].links[0].from_socket if e.inputs[1].is_linked else pts,.332 if y<120 else .056,-75,-600),e.inputs[1])
 return plate('Interrupted tape',x,y,w,h,m,z,p)
def cutprint(word,coords,path,tape,font,ink,level):
 x,y,w,h=coords
 target=across(word+' / broken',path,y,level)
 o=text(word,0,0,w,h,ink,0,target,font)
 plate('Interrupted',0,*tape[:1],w,tape[1],'010101',1,target)
 return target
def dotted(p,x,y,color,z0):
 for i in range(12):
  if i%4==0:continue
  tile('Pip',x+i*13,y,3,3,color,z0,p)
# Gliding black tape eats into "crisis" from the top, with the laboratory
# name one plane in front of the tape.
q=across('Headline • superscript alpha',[(7018,-42),(7021,110),(7024,162),(7027,194),(7033,211),(7039,212),(7046,201),(7067,165),(7096,115),(7119,75),(7202,-697),(7212,-735),(7254,-816),(7279,-857),(7374,-1048),(7438,-1190)],664,102)
ex=exposed('Title reveal',[(7018,0),(7021,14),(7023,84),(7024,137),(7026,212),(7030,255)])
def split_lamp(half):
 m,t,out=shader('Line jump','ffffff')
 coord=node(t,'TexCoord',-1420,230).outputs['Window']
 threshold=sep(t,coord,1,-1220,220)
 band=mathnode(t,'GREATER_THAN',threshold,.347,-760,190)
 anim=variable(t,[(7018,0),(7021,.006),(7023,.089),(7024,.252),(7026,.66),(7030,1)],'Initial')
 glitch=variable(t,[(7027,0),(7028,1),(7029,1),(7030,0)],'Offset')
 fader=mathnode(t,'MULTIPLY',band,glitch,-274,420)
 if not half:fader=mathnode(t,'SUBTRACT',1,fader,-56,235)
 lighting(m,t,mathnode(t,'MULTIPLY',fader,anim,177,-87))
 return m
for dx in (0,556):
 lamp=split_lamp(dx>0)
 text('DI',dx,4,120,90,lamp,0,q,'Display',tracking=1)
 text('BOLIC',dx+242,1,386,91,lamp,0,q,'Display',tracking=2.4)
text('α',133,3,93,93,ex,0,q,'Alpha')
text('CRISIS',-7,114,427,96,ex,.1,q,'Display',tracking=2.5)
voidline(q,-6,52,1098,44,[(7030,.00001),(7031,.12),(7032,.575),(7033,.907),(7034,.959),(7037,.994),(7040,1),(7055,1),(7060,.989),(7096,.998),(7119,1)],1)
voidline(q,-6,169,1098,41,[(7036,.00001),(7038,.05),(7040,.543),(7042,.92),(7044,.993),(7067,.999),(7096,.994),(7119,.99)],1)
q.rotation_euler.z=.006
visibility(q,(7019,hi))
# Further information bleeds through from the previous page.
for j in range(3):
 o=tile('Light leak',95+j*18,753+12*j,182-36*j,4+j*3,'d5d5d5',-1)
 show(o,(7017,7119))
q=across('Pharmaceuticals / overprint',[(7017,357),(7096,234),(7119,197),(7202,-480)],270,109)
q.rotation_euler.z=radians(-90)
text('HAYDN PHARMACEUTICALS',0,0,606,30,snow,0,q,'Bold',tracking=2)
for x0,w0,offset in [(0,59,10),(87,42,17),(177,66,7),(281,66,23),(355,61,10),(461,45,18),(533,47,8)]:
 plate('Dissolved',x0,offset,w0,2.2,'030303',1,q)
for i,(x0,y0,w0,h0) in enumerate([(288,-51,6,37),(286,-184,3,144),(282,-164,7,52),(304,-119,3,50)]):
 plate('Side note',x0,y0,w0,h0,'939393',2,q)
engraved=across('Diagnostic line',[(7017,351),(7096,217),(7119,179),(7200,-586)],268,108)
growing('Trace',engraved,[(7064,0),(7070,.25),(7079,.72),(7088,1)],[(0,0),(411,-220)],1.6,'868686',1)
baseline=across('Trace from left edge',[(7017,262),(7053,160),(7096,78),(7119,30),(7200,-710)],941,119)
growing('Line I',baseline,[(7026,0),(7029,.19),(7033,.58),(7038,.944),(7044,1),(7051,.85),(7054,.01)],[(225,-195),(967,-618)],1.52,'808080',0)
growing('Line II',baseline,[(7038,0),(7041,.21),(7046,.57),(7050,.9),(7055,1)],[(0,0),(739,-422)],2.7,'cdcdcd',.5)
def sentinel(name,track,c,top,instance):
 p=across(name,track,top,79)
 text('IFRIT',0,-70,241,145,c,0,p,'Display',tracking=15)
 plate('Slit',-6,18,252,15,'020202',1,p)
 if instance:plate('Optical slit',-2,-2,9,91,'070707',2,p)
 return p
sentinel('IFRIT / optical code',[(7017,1781),(7026,1715),(7046,1653),(7096,1490),(7119,1413),(7202,602),(7236,578),(7254,559),(7279,527),(7374,320),(7420,236),(7438,201)],exposed('Case number',[(7019,0),(7026,166),(7048,136),(7119,142),(7202,108),(7279,102),(7374,146),(7438,122)]),167,False)
sentinel('IFRIT / foil',[(7017,2664),(7202,1415),(7254,1341),(7279,1308),(7374,1230),(7420,1139),(7438,1100)],'efefef',168,True)
section('06    Referral and seal')
def indication(name,track,y,z,mode):
 p=across(name,track,y,z)
 ink=snow if mode else '363636'
 plate('Legend',0,0,100,20,ink,0,p)
 text('INFO',51,4.6,34,11.3,'0f0f0f',1,p,'Bold')
 for i in (-12,-4,9,22):i0=plate('Pip',112,12+i,8,8,ink,2,p)
 for j in range(5):
  star=tile('Seal',146+22*cos(tau*j/5-.5),37+22*sin(tau*j/5-.5),16,37,ink,3+j*.1,p)
  star.rotation_euler.z=j*tau/5
 plate('Abrasion',-4,-2,193,74,texture_ink('Torn','salt',.21,True),5,p)
 for k in (2,23,35):
  o=tile('Through mark',k,10,7,20,'393939' if mode else '141414',6,p);o.rotation_euler.z=.34
 return p
indication('INFO / primary',[(7017,1715),(7050,1639),(7096,1533),(7119,1482),(7200,476),(7202,452),(7214,441),(7254,421),(7280,380),(7374,275),(7420,161),(7438,127)],845,113,True)
indication('INFO / remnant',[(7017,2187),(7119,2014),(7202,1185),(7212,1149),(7254,1082),(7279,1043),(7374,955),(7420,841),(7438,795)],835,72,False)
label1=across('TEST FACILITY',[(7017,2843),(7202,1507),(7254,1429),(7279,1388),(7374,1301),(7420,1217),(7438,1182)],646,32)
frost=exposed('Lab in reflection',[(7202,18),(7214,93),(7221,17),(7227,85),(7237,26),(7256,52),(7265,8),(7279,32),(7374,23),(7382,81),(7389,18),(7400,75),(7406,47),(7412,29),(7421,58),(7427,11),(7435,41)])
text('LAB-1',0,0,250,58,frost,0,label1,'Industrial',tracking=4)
q=across('Registration',[(7017,2650),(7202,1445),(7254,1374),(7280,1341),(7374,1288),(7410,1224),(7438,1175)],688,34)
group_mark=group('Film stamp',93,160,0,q);group_mark.rotation_euler.z=-.601
noisy=texture_ink('Stamp','salt',.63,cut=True)
for x,y in [(-110,-67),(0,-67),(-110,36)]:
 border('Printed cube',x,y,108,83,noisy,28,0,group_mark)
plate('Stamped',-37,-8,58,48,noisy,1,group_mark)
p=across('Experiment',[(7017,2660),(7202,1960),(7254,1877),(7279,1828),(7374,1735),(7420,1623),(7438,1579)],692,39)
text('LAB-1',-1,0,75,18,'c8c8c8',0,p,'Display')
text('EXPERIMENT',0,24,156,18,'cccccc',0,p,'Display',tracking=.6)
tile('Pivot',-12,32,7,7,'cecece',1,p)
growing('Trace',p,[(7252,0),(7259,.16),(7267,.46),(7276,1),(7280,1),(7374,.01)],[(0,12),(-786,-498)],1.5,'9a9a9a',2)
p=across('Line C',[(7374,1436),(7420,1322),(7438,1272)],650,114)
growing('Trace',p,[(7373,.44),(7374,1)],[(0,0),(766,-452)],2.64,'ebebeb',1)
growing('Trace',p,[(7388,.01),(7395,.41),(7408,.93),(7416,1)], [(-310,-67),(335,-389)],1.4,'737373',1)
visibility(p,(7374,hi))
# Reflected dust and an archive tile just outside the second frame.
stone=across('Crystal',[(7017,3330),(7202,2095),(7254,1965),(7280,1918),(7374,1827),(7420,1760),(7438,1721)],541,11)
for i in range(11):
 x=randomizer.uniform(-25,59);y=randomizer.uniform(-35,139);d=randomizer.uniform(10,42)
 pts=[(x+d*cos(a*tau/6),y+d*randomizer.uniform(.77,1.24)*sin(a*tau/6)) for a in range(6)]
 for j in range(6):
  poly('Fractured side',[pts[j],pts[(j+1)%6],(x-2,y+3)],tone(randomizer.randrange(6,46)),i,stone)
for k in range(2):orbit('Contour',42,53,117,'242424',1,1+k,stone,aspect=.394,start=70+k*53,end=255)
q=across('Highly confidential',[(7374,983),(7392,965),(7410,920),(7420,897),(7438,855)],525,96)
c0=exposed('Confidential',[(7387,0),(7390,16),(7392,112),(7394,15),(7400,46),(7403,102),(7410,124),(7438,149)])
c1=exposed('Highly',[(7390,0),(7393,53),(7394,106),(7398,26),(7405,110),(7410,130)])
text('HIGHLY',0,0,277,50,c1,1,q,'Display',tracking=1)
text('CONFIDENTIAL',0,57,542,50,c0,1,q,'Display',tracking=1)
plate('Cut',0,17,292,16,'010101',1.5,q)
voidline(q,0,28,600,90,[(7388,.00001),(7394,.24),(7402,.33),(7418,.183)],2)
border('Stop',3,-50,9,9,'8b8b8b',1,3,q)
tile('Stop',7,-25,9,9,silver,3,q)
visibility(q,(7390,hi))
# A shadow of the label enters on the right before the cut.
p=across('Return',[(7374,2161),(7410,1989),(7438,1859)],670,99)
text('DIABOLIC',0,0,625,90,snow,1,p,'Display');text('CRISIS',0,121,435,91,snow,1,p,'Display')
voidline(p,-6,47,1106,44,.975,2)
visibility(p,(7410,hi))
for f,label in [(7017,'Haydn'),(7021,'Diabolic crisis'),(7062,'Confidential'),(7120,'Incident'),(7202,'Negative plate'),(7280,'Isolate'),(7374,'Classified'),(7383,'Cross exposure'),(7435,'Dislocation')]:tag(f,label)
