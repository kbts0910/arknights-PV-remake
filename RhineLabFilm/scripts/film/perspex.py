"""Shallow moulded ridges, integral folded tabs and lathed screw caps.
A common shader group reads the exposure of the linked copy in the rack.
No texture coordinates ever sample anything outside the object or gate.
"""
def paper_lane():
 group=b.data.node_groups.new('Archive • daylight through the trays','ShaderNodeTree')
 outputs=['Cap','Plane','Edge','Tab','Fold','Gold','Inset','Groove','Hot slot','Rim','Side','Reflected light','Under']
 for name in outputs:group.interface.new_socket(name=name,in_out='OUTPUT',socket_type='NodeSocketColor')
 t=group
 target=t.nodes.new('NodeGroupOutput');target.location=(5993,22)
 def ramp(q,stops,x,y,mode='LINEAR'):
  n=node(t,'ValToRGB',x,y)
  d=n.color_ramp;d.interpolation=mode
  while len(d.elements)>1:d.elements.remove(d.elements[-1])
  for i,(v,c) in enumerate(stops):
   el=d.elements.new(v) if i else d.elements[0]
   el.position=v
   el.color=col(c) if isinstance(c,str) else (float(c),)*3+(1,)
  wire(t,q,n.inputs[0])
  return n.outputs[0]
 def mul(a,z,x,y,cl=False):return mathnode(t,'MULTIPLY',a,z,x,y,cl)
 def add(a,z,x,y,cl=False):return mathnode(t,'ADD',a,z,x,y,cl)
 def sub(a,z,x,y,cl=False):return mathnode(t,'SUBTRACT',a,z,x,y,cl)
 def inv(a,x,y):return sub(1,a,x,y)
 def rgb8(r,g,b0):
  return bytes((r,g,b0)).hex()
 coords=node(t,'TexCoord',-3320,300);coord=coords.outputs
 u,v,h=unpack(t,coord['Generated'],-3111,280)
 X,Y,W=unpack(t,coord['Window'],-2990,-2000)
 info=node(t,'ObjectInfo',-3270,1020)
 a,b0,c=unpack(t,info.outputs['Color'],-3055,1039)
 strength=mul(inv(info.outputs['Alpha'],-2993,1658),1/.84,-2716,1667,True)
 # Interpolate through three exposure points on the long edge.
 linear=mix(t,u,a,c,-2747,1122)
 v0=mix(t,.5,a,c,-2747,814)
 delta=sub(b0,v0,-2442,804)
 gate=mul(mul(u,inv(u,-2813,237),-2582,254),4,-2383,216)
 tone=add(linear,mul(gate,delta,-2172,796),-1940,1019)
 # The negative side of the wave is seen mostly at grazing incidence.
 index=info.outputs['Object Index']
 bank=mathnode(t,'GREATER_THAN',index,54,-2683,2133)
 row_id=sub(index,mul(bank,64,-2463,2298),-2260,2116)
 back=mathnode(t,'LESS_THAN',row_id,16,-2098,1829)
 cold=animate(t,'Lens faces the rails',[(744,0),(813,0),(845,.21),(952,.33),(976,.73),(1006,1.)],-730,-2264)
 # Printed plastic uses the same pigment as the side, with additional
 # occlusion from the top of the next leaf.
 detail=ramp(v,[(0,.544),(.049,.52),(.146,.531),(.229,.527),(.264,.576),(.30,.52),(.445,.537),
       (.488,.59),(.55,.575),(.61,.47),(.693,.464),(.81,.372),(.91,.312),(1,.432)],-1860,1760)
 glint=mul(sub(detail,.50,-1511,1670),.19,-1291,1534)
 u0=ramp(u,[(0,.3),(.016,.0),(.056,.03),(.083,.04),(.112,0),(.955,0),(.998,.18)],-1740,1336)
 z0=add(tone,glint,-887,1141)
 top=add(z0,mul(u0,.04,-971,1356),-687,1112)
 vertical=inv(h,-2845,-473)
 rib=ramp(vertical,[(0,.955),(.003,.78),(.012,.683),(.014,.64),(.02,.601),(.026,.54),(.042,.46),
   (.073,.325),(.094,.241),(.202,.16),(.27,.116),(.384,.44),(.49,.815),(.62,.684),(.76,.362),(1,0)],-1894,443)
 # Darker cards hold a much deeper pool of trapped light.
 shade=mul(sub(.96,tone,-1931,-58),.453,-1719,-61)
 trans=add(shade,.043,-1474,64)
 tint=mul(sub(rib,.695,-1438,380),trans,-1216,550)
 front=add(tone,tint,-563,574)
 # Return light on the solid end of the perspex.
 rim=ramp(v,[(0,.61),(.19,.457),(.252,.515),(.302,.769),(.387,.73),(.571,.543),(.640,.47),
  (.679,.419),(.706,.672),(.765,.629),(.804,.42),(.887,.290),(.956,.267),(1,.448)],-1935,-454)
 radiance=ramp(vertical,[(0,.515),(.024,.492),(.051,.482),(.092,.507),(.142,.597),(.214,.717),(.296,.742),
   (.363,.804),(.407,.807),(.525,.812),(.635,.745),(.83,.28),(1,.198)],-1952,-812,'EASE')
 gain=mul(sub(radiance,.535,-1487,-811),.484,-1293,-820)
 row=mul(sub(rim,.5,-1497,-389),.144,-1288,-375)
 end=add(add(tone,row,-980,-396),gain,-716,-493)
 extra=mul(back,.025,-785,-1027)
 end=add(end,extra,-244,-606)
 end=mathnode(t,'MINIMUM',end,.96,-53,-734)
 def pigment(q,y):
  w=[(0,28,14,11),(92,121,92,65),(122,151,122,93),(144,166,144,121),
     (160,180,160,142),(181,199,181,166),(200,215,200,188),(215,226,215,206),
     (223,232,223,217),(229,234,229,226),(248,255,248,246),(255,255,255,255)]
  z=[(0,27,16,12),(110,131,110,93),(147,161,147,130),(162,175,162,149),
     (182,195,182,172),(201,214,201,192),(218,228,218,212),(229,234,229,226),(255,255,255,251)]
  a=ramp(q,[(v/255,rgb8(r,g,b0)) for v,r,g,b0 in w],162,y)
  c=ramp(q,[(v/255,rgb8(r,g,b0)) for v,r,g,b0 in z],172,y-330)
  return mix(t,cold,a,c,556,y-89)
 # The deeper tiers see the shade of the case immediately in front.
 # A narrow dark line survives at the root of each gap, even when the
 # upper rail catches near-white light.
 depth=ramp(vertical,[(.0,0),(.022,0),(.049,.017),(.089,.075),(.132,.20),(.22,.33),
   (.34,.474),(.507,.786),(.7,.94),(1.,1.)],-3101,-3878)
 amount=animate(t,'Depth under front lip',[(673,.21),(680,.27),(684,.18),(691,.254),
   (696,.264),(699,.329),(702,.175),(705,.271),(711,.372),(724,.35),(730,.314),(737,.074),(744,.072),
   (755,.059),(767,.032),(780,.0)],-2651,-4025)
 fshadow=mul(depth,amount,-2136,-3865)
 front=sub(front,fshadow,-157,-1452)
 soot=animate(t,'Edge contact',[(673,.138),(675,.113),(681,.138),(687,.09),(694,.203),
   (697,.34),(699,.323),(700,.368),(702,.463),(704,.622),(709,.61),(721,.555),(729,.529),(734,.207),
   (739,.117),(744,.143),(749,.245),(760,.227),(772,.11),(793,.018),(823,.017),(831,.0)],-2127,-4358)
 shaded=ramp(vertical,[(0,.005),(.03,.048),(.09,.103),(.173,.156),(.235,.181),(.309,.283),(.423,.406),
    (.503,.592),(.609,.697),(.731,.75),(1.,.73)],-2320,-4626)
 cut=mul(soot,shaded,-1903,-4318)
 end=sub(end,cut,-1316,-4202)
 end=sub(end,animate(t,'Rim balance',[(673,.027),(681,.039),(687,.05),(695,.077),(697,.052),(701,.061),(704,-.012),(711,.008),(729,.009),(740,.019),(767,.02),(780,.012),(803,.012),(830,.011),(841,.0)],-1285,-3872),-966,-4071)
 tpl=pigment(top,1450)
 fr=pigment(front,789)
 ed=pigment(end,91)
 # The narrow amber reflection rides a pair of actual shoulders. Keep
 # the centre bright, with a dark return just below the lip.
 amber=ramp(v,[(0,'f7e5cd'),(.224,'fff2d8'),(.31,'ffffed'),(.417,'fff9dd'),(.51,'ffeac3'),
    (.57,'f9dfa9'),(.65,'e0c29e'),(.81,'c89f77'),(1,'f5dbbe')],1398,1951)
 topcoat=mix(t,mul(strength,.716,946,1672),tpl,amber,1654,1446)
 daylight=mix(t,mul(strength,.385,957,1098),fr,col('ffdeaa'),1400,1057)
 wall=mix(t,mul(strength,.68,1050,92),ed,col('fff5ce'),1441,241)
 far_edge=animate(t,'Fresnel • channel',[(673,.597),(678,.748),(680,.787),(686,.404),(690,.335),(694,.551),(696,.728),(698,.765),(700,.824),(701,.623),(704,.113),(711,.0),(724,.0),(730,.038),(735,.389),(738,.418),(746,.087),(764,.012),(779,.086),(823,.129),(845,.0)],151,-2078)
 reflected=ramp(vertical,[(0,0),(.018,.078),(.034,.195),(.051,.417),(.077,.574),(.117,.898),
    (.226,1.),(.32,.875),(.415,.512),(.606,.156),(.74,0.)],53,-1588)
 reflected=mul(reflected,far_edge,601,-1474)
 wall=mix(t,reflected,wall,col('fffaff'),1018,-455)
 # Metal and die-pressed edges. These follow the lamp indirectly.
 tabtop=mix(t,.784,topcoat,col('e5d7cd'),1952,797)
 fold=mix(t,.498,daylight,col('cbb6a8'),1961,506)
 fold=mix(t,back,fold,col('c6afa0'),2340,424)
 tabtop=mix(t,back,tabtop,col('fff7eb'),2321,771)
 tabtop=mix(t,strength,tabtop,col('fff5ca'),2638,763)
 fold=mix(t,mul(strength,.78,2554,539),fold,col('ffe096'),2798,471)
 # Overhead strip light seen at a grazing angle on the wall. The
 # reflection crosses the opposite face while the cards are climbing.
 bounce=animate(t,'Wall bounce',[(673,.0),(691,.0),(695,.112),(697,.197),(700,.493),
   (703,.365),(705,.366),(709,.0)],-1216,-4481)
 lobe=ramp(X,[(0,.0),(.226,.08),(.384,.585),(.538,1),(.686,.933),(.753,.82),(1,.716)],-1495,-4733)
 throw=mul(bounce,lobe,-996,-4677)
 weight_front=ramp(vertical,[(0,.14),(.086,.195),(.216,.286),(.36,.43),(.549,.777),(.745,.88),(1,.93)],-1126,-4892)
 daylight=mix(t,mul(throw,weight_front,-676,-4819),daylight,col('fff5eb'),3019,1195)
 slot=mix(t,.746,fr,col('c6afa0'),1924,215)
 dark=mix(t,.18,fr,col('88705c'),2021,-168)
 spot=mix(t,.048,fr,col('f8ebe3'),2113,-448)
 notch=mix(t,.131,fr,col('7d6251'),2310,-790)
 gleam=mix(t,.128,topcoat,col('fff6f0'),2441,-1118)
 seam=mix(t,.087,wall,col('ffdccc'),2625,-1402)
 # Foreground falloff differs from the soft lighting at the back.
 offset=animate(t,'Near falloff',[(673,.018),(682,.012),(707,.024),(714,.016),(726,.065),(736,.181),(744,.285),(754,.245),(764,.232),(770,.19),(777,.145),(787,.167),(815,.092),
    (822,.137),(829,.055),(834,.001)],-2357,-2010)
 toward=mathnode(t,'DIVIDE',Y,offset,-2164,-1914,True)
 fade=ramp(toward,[(0,1),(.13,.91),(.4,.535),(.675,.174),(.912,.019),(1,0)],-1715,-1835,'EASE')
 distance=ramp(X,[(0,.0),(.742,0),(.83,.029),(.902,.167),(.963,.553),(1,.982)],-1744,-2291)
 far=animate(t,'Right falloff',[(673,.97),(720,.92),(736,.77),(744,.71),(766,.24),(789,.614),(819,.663),(842,.657),(946,.627),
   (960,.091),(980,.0)],-1217,-2650)
 weight=add(fade,mul(far,distance,-891,-2248),-559,-2007,True)
 factor=animate(t,'Hold detail on turn',[(744,1),(825,1),(838,.45),(946,.44),(969,0)],-491,-2312)
 weight=mul(weight,factor,938,-1883,True)
 soffit=animate(t,'Top falloff',[(673,.23),(685,.28),(699,.225),(709,.203),(723,.216),(733,.242),(744,.41),(754,.39),(766,.36),(789,.366),(819,.343),(834,.636),
    (846,.78),(944,.764),(959,.85),(976,.95),(991,.971)],-2915,-2873)
 apex=mathnode(t,'DIVIDE',inv(Y,-2514,-2670),soffit,-2201,-2779,True)
 air=ramp(apex,[(0,1),(.18,.97),(.412,.712),(.742,.151),(1,.0)],-1826,-2986,'EASE')
 weight=add(weight,air,1290,-1723,True)
 # The light dies across the last bay and along both walls.
 slopes=ramp(X,[(0,.31),(.14,.093),(.312,.0),(.64,.0),(.865,.127),(1,.85)],-1420,-3264)
 horizon=animate(t,'Frost bank',[(673,.173),(680,.124),(691,.268),(699,.305),(706,.309),(728,.375),(737,.489),(744,.671),(765,.93),(782,.405),(833,.521),(850,.432),(944,.561),(973,.053),(998,0)],-811,-3370)
 weight=add(weight,mul(slopes,horizon,40,-3031),1504,-1823,True)

 arrival_lim=ramp(X,[(0,0),(.391,0),(.524,.07),(.593,.197),(.658,.591),(.735,.971),(.78,1),(.991,1)],-3146,-5122)
 side_in=animate(t,'Morning',[(673,.07),(677,.7),(681,1.),(684,.87),(688,.486),(693,.184),(699,.01),(708,.0)],-2801,-5288)
 weight=add(weight,mul(arrival_lim,side_in,-2369,-5031),1695,-2644,True)
 late=animate(t,'Isolation of the cartridge',[(744,0),(838,.078),(945,.062),(958,.56),(975,.92),(992,1.)],-649,-3784)
 weight=add(weight,mul(bank,late,300,-3361),1767,-1826,True)
 alpha=inv(weight,1649,-2155)
 inputs=[topcoat,daylight,wall,tabtop,fold,slot,dark,notch,spot,gleam,seam,amber,alpha]
 for j,(name,vv) in enumerate(zip(outputs,inputs)):
  val=mix(t,weight,vv,col('eae5e2'),3554+(j%4)*380,2151-j*361) if name!='Under' else vv
  wire(t,val,target.inputs[name])
 return group
def tray_hardware():
 group=paper_lane()
 pool={}
 def material(name,channel,tint=None,lam=.34):
  if name in pool:return pool[name]
  m,t,out=shader('Laminate • '+name,'d1bfae')
  g=t.nodes.new('ShaderNodeGroup');g.node_tree=group;g.location=(-598,306);g.width=245
  q=g.outputs[channel]
  if tint:
   mixink=mix(t,lam,q,col(tint),-230,250)
   q=mix(t,g.outputs['Under'],col('eae5e2'),mixink,93,287)
  wire(t,q,out)
  pool[name]=m
  return m
 face=material('Front','Plane')
 roof=material('Top','Cap')
 side=material('Side','Edge')
 tag=material('Paper','Fold')
 white=material('Folded edge','Tab')
 line=material('Die','Groove')
 flash=material('Light pool','Hot slot')
 ridge=material('Bead','Rim')
 bevel=material('Polished shoulder','Side')
 patina=material('Inside ridge','Inset')
 wall=material('Return','Gold')
 V=[];F=[];idx=[]
 def patch(pts,m):
  q=len(V);V.extend(pts);F.append(tuple(range(q,len(V))));idx.append(m)
 def stage(m,pts,y=-.0007):patch([(x,y,3.7-z) for x,z in pts],m)
 def panel(m,x,z,w,h,y=-.0007):stage(m,[(x,z),(x+w,z),(x+w,z+h),(x,z+h)],y)
 def top(m,x,y,w,d,z=3.701):
  patch([(x,y,z),(x+w,y,z),(x+w,y+d,z),(x,y+d,z)],m)
 def mark(m,pts,w,y=-.001):
  for a,b0 in zip(pts,pts[1:]):
   ux,uz=(b0[0]-a[0],b0[1]-a[1]);k=w/math.hypot(ux,uz);u,k=uz*k,-ux*k
   stage(m,[a,b0,(b0[0]+u,b0[1]+k),(a[0]+u,a[1]+k)],y)
 top(white,-2.299,0,.254,.131,3.7023)
 panel(tag,-2.299,0,.254,.208,-.0022)
 panel(wall,-2.298,.201,.253,.009,-.0024)
 panel(flash,-2.299,0,.006,.204,-.0026)
 # The border around the tab, two long rails and the stepped seam on
 # the last two inches ahead of the countersunk fastener.
 top(ridge,-2.49,.044,4.978,.0043)
 top(ridge,-2.49,.154,4.978,.0067)
 top(roof,-2.49,.253,4.97,.017)
 patch([(-2.502,v,z) for v,z in [(.092,3.68),(.106,3.68),(.106,.076),(.092,.076)]],bevel)
 for x in (-2.487,-2.395,2.475):
  panel(line,x,.006,.008,3.65)
 panel(flash,-2.45,.028,4.92,.005)
 panel(patina,-2.45,.041,4.92,.006)
 track=[(-2.315,.29),(-2.102,.29),(-1.994,.212),(-.864,.212),(-.762,.272),(.281,.272),(.342,.219),(.429,.219),(.529,.279),
  (1.045,.279),(1.131,.221),(1.211,.221),(1.266,.271),(1.789,.271),(1.858,.192),(2.291,.192),(2.40,.164)]
 mark(line,track,.0088)
 mark(flash,[(x,z+.011) for x,z in track],.0066)
 stage(flash,[(1.763,.291),(1.858,.202),(2.301,.202),(2.42,.156),(2.48,.164),(2.48,.335),(1.71,.335)])
 # Shallow screw. The dark crescent and pearly cap meet above the seat.
 support=material('Seat','Plane','eddaca',.276)
 edge=material('Screw shoulder','Plane','d5ad87',.332)
 key=material('Screw tool','Inset','341c12',.969)
 shine=material('Screw edge','Plane','fff9f3',.856)
 rust=material('Screw / shaded','Inset','623f23',.894)
 grain=material('Metal','Plane','d3b08f',.418)
 def bolt(cx,cz,radius):
  def pt(r,y,k):
   a=2*pi*k/32
   return (cx+radius*r*cos(a),-y,3.7-cz+radius*r*sin(a))
  for i in range(32):
   metal=key if 8<=i<=14 else rust if 7<=i<17 or 25<=i<29 else shine if 2<=i<=6 else grain
   pts=[(1.,.002),(.944,.0043),(.843,.0074),(.683,.0087),(.462,.008),(.001,.012)]
   for j,(ra,ya) in enumerate(pts[:-1]):
    rb,yb=pts[j+1]
    m=[support,shine if 1<=i<=15 else edge,metal,metal if i<=15 else edge,shine if 14<=i<=21 else grain][j]
    patch([pt(ra,ya,i),pt(ra,ya,i+1),pt(rb,yb,i+1),pt(rb,yb,i)],m)
  for phi in (-.831,.741):
   def tool(x,z):return cx+x*cos(phi)-z*sin(phi),cz+x*sin(phi)+z*cos(phi)
   stage(key,[tool(x,z) for x,z in [(-.023,-.0024),(.023,-.0024),(.023,.0024),(-.023,.0024)]],-.0126)
  panel(shine,cx-.017,cz-.002,.021,.018,-.0132)
 bolt(2.389,.154,.0632)
 # Geometric details are part of the shared mesh. The solid is given a
 # tightly controlled chamfer without bevel modifiers on every copy.
 data=case
 v=[tuple(v.co) for v in data.vertices]
 polys=[tuple(p.vertices) for p in data.polygons]
 mats=[face,face,roof,roof,side,side]
 offset=len(v)
 data.clear_geometry();data.materials.clear()
 data.from_pydata(v+V,[],polys+[tuple(j+offset for j in p) for p in F])
 ids={}
 for m in mats+idx:
  if m not in ids:ids[m]=len(ids);data.materials.append(m)
 for p,m in zip(data.polygons,mats+idx):p.material_index=ids[m]
 data.update()
 data.name='Trays • 5m twin rail, notch, tab & cap'
 return pool
def lightwell():
 # Much of the cabinet behind the first wave is seen only through
 # millimetre-wide vertical gaps. The light inside travels with the crest
 # and its shadow reaches the far wall a little later.
 m,t,out=shader('Deep cabinet • travelling shadow','d6c6bb')
 u,v,_=unpack(t,node(t,'TexCoord',-2038,175).outputs['Window'],-1845,141)
 x=animate(t,'Light well / lateral',[(673,.36),(684,.478),(690,.524),(694,.548),
     (697,.578),(699,.613),(701,.677),(705,.732),(712,.769),(723,.832),(735,.972)],-1916,-212)
 y=animate(t,'Light well / height',[(686,.411),(694,.39),(697,.451),(699,.497),(701,.285),(703,.116),
     (707,.336),(717,.443),(728,.442)],-1905,-408)
 def sq(z,k,x,y):
  a=mathnode(t,'MULTIPLY',z,z,x,y)
  return mathnode(t,'MULTIPLY',a,k,x+186,y)
 span=sq(mathnode(t,'SUBTRACT',u,x,-1582,389),-21.,-1385,529)
 height=sq(mathnode(t,'SUBTRACT',v,y,-1609,37),-2.84,-1373,65)
 fall=mathnode(t,'POWER',2.7182818,mathnode(t,'ADD',span,height,-851,352),-639,291)
 energy=animate(t,'Backlight dip',[(673,.0),(680,.08),(685,.19),(690,.236),
    (695,.24),(696,.217),(697,.252),(698,.298),(699,.363),(700,.399),(701,.547),
    (702,.663),(704,.238),(708,.201),(719,.196),(727,.111),(737,.0)],-528,-97)
 gain=mathnode(t,'MULTIPLY',energy,fall,-330,244)
 wire(t,mix(t,gain,col('eae5e2'),col('835838'),-114,252),out)
 a=mesh('Well • back wall',[(17.92,-31,-20),(17.92,32,-20),(17.92,32,18),(17.92,-31,18)],
    [(0,1,2,3)],m)
 show(a,(673,737))
