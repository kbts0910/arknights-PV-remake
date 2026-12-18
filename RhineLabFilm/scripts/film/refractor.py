"""Cold-start tint, punches and the eleven gold vanes below the front film.
The angular offset of their second image vanishes as the sheet clears.
"""
def polarise(part,members):
 # The index paper sees the rack lights before entering the cold light
 # of the inspection table. It is physically independent of the top tab.
 def paint(o,m):
  o.data.materials[0]=m
 stock,t,screen=shader('Adhesive paper • lit from the rim','e5dbd6')
 h=sep(t,node(t,'TexCoord',-1100,120).outputs['Generated'],1,-877,118)
 tones=[(771,'d4c0a9','e6d8ca'),(788,'e4d5c9','f1e7e0'),(813,'e4ded7','f1e9e6'),
        (829,'d6c8b7','e5d9ce'),(842,'d4c7b6','e1d8d2'),(945,'cfc4b2','dfd8d4'),
        (964,'d6ccbf','e8ddd9'),(978,'e2dad3','eae3df'),(986,'e7e0dc','e9e6e3'),(1014,'e9e8e6','ebe7e4')]
 colors=[]
 for j in range(2):
  v=node(t,'RGB',-751,-166-319*j)
  for q in tones:key(v.outputs[0],'default_value',q[0],col(q[j+1]))
  colors.append(v.outputs[0])
 wire(t,mix(t,h,*colors[::-1],-250,0),screen)
 paint(part('Label / background'),stock)
 stamp=next(o for o in members if o.type=='FONT' and o.data.body=='RHINE LAB,LLC.')
 foil=stamp.data.materials[0].node_tree
 paint_socket=foil.nodes['Emission'].inputs[0]
 original=paint_socket.links[0].from_socket
 raised=animate(foil,'Warm impression',[(756,.431),(776,.814),(817,.937),(825,.817),(835,0)],-176,-1366)
 wire(foil,mix(foil,raised,original,col('67391e'),412,-576),paint_socket)
 tab=coloranim('Fold • kraft',[(756,'e2c496'),(765,'d9c0a3'),(774,'c5ac91'),(810,'bfac98'),(829,'b09b86'),(844,'aa9681'),(951,'aa9681'),
       (963,'bba893'),(977,'c6b19f'),(988,'cbb3a1'),(1024,'cdb5a3')])
 paint(part('Index / folded tab'),tab)
 def drift(o,cues):
  base=o.location.copy();o.animation_data_clear()
  for f,x,y,z in cues:key(o,'location',f,base+Vector((x,-y,z)))
  if o.type!='EMPTY':show(o,(756,1024))
 for o in [part('Index / lip'),part('Index / folded tab')]:
  drift(o,[(771,-12,4,0),(816,-11,5,0),(846,-9.3,3.,0),(944,-9.3,3.,0),(961,-5,2,0),(968,-1.5,2,0),(1010,.66,1.9,0)])
 # x,y,z are specified on the decal plate. It already carries its
 # translation for the outgoing shot, so clear the earlier transform.
 o=part('Sheet / 001');o.location=(0,0,0)
 drift(o,[(771,4,9,0),(814,4,9,0),(829,2.2,5.5,0),(843,1.3,5.7,0),(945,1.3,5.7,0),
          (966,0,4.7,0),(980,1.,1.7,0),(1000,.65,.9,0),(1024,-.15,2.5,0)])
 # Bevel flashes on when the shutter finishes rotating. The recessed
 # bushing remains visible for the full transition.
 rim=coloranim('Shutter • grazing highlight',[(980,'e3dcd7'),(996,'e1d9d1'),(1012,'ddd3c9'),
  (1013,'c7bdb4'),(1016,'a09082'),(1019,'766353'),(1024,'806457')])
 fill=coloranim('Shutter • exposed front',[(980,'e7dfd8'),(996,'e5ddd8'),(1007,'e9e1dd'),(1024,'e4dcd6')])
 for o in members:
  if o.name.startswith('Vent / reflection'):paint(o,rim)
  elif o.name.split('.')[0]=='Vent':paint(o,fill)
def louvres(cases):
 # Transparent polymer shows the nearer side of each blade higher up in
 # the case. They travel back into their seats as the index is decrypted.
 image=obj('Diffuser • refracted blades',None,hero)
 vane=coloranim('Vane / reflected',[(771,'d2af90'),(827,'d2b7a0'),(836,'ddd0c5'),(846,'d8cdc5'),
     (856,'dacfc9'),(946,'dacfc9'),(961,'dcd2ca'),(974,'dfd7cf'),(981,'e5dedb'),(985,'e9e2dd'),(992,'e4dcd7'),(1006,'ece3dc'),(1010,'eae3da')])
 base=coloranim('Vane / pivot',[(771,'e2c6b9'),(838,'d8cfc8'),(849,'d9cec8'),(962,'d4c9bf'),(976,'e1d8cf'),(985,'e9e1db'),
   (992,'e2d9d4'),(1008,'eae5e0'),(1013,'d7cbbf'),(1018,'b2a395'),(1024,'9a887b')])
 def shapes(name,points,mat,start=783,stop=1012):
  verts=[];faces=[]
  for i in range(11):
   st=len(verts)
   verts.extend([(x+i*26.45,0,-y) for x,y in points])
   faces.append(tuple(range(st,len(verts))))
  o=mesh(name,verts,faces,mat,image);show(o,(start,stop));return o
 shapes('Shutters / bevel',[(0,30),(20,0),(38.2,0),(18.2,30)],vane)
 bead=shapes('Shutters / pins',[(-11,51),(-3,39),(-1.9,50)],base,783,1024)
 for f,x,y,k in [(771,0,0,1),(976,0,0,.95),(988,2,5,1.22),(1008,-2,1,1.05),(1015,1.8,6,.58),(1024,3.5,11,.542)]:
  key(bead,'location',f,(x,-.0001,-y));key(bead,'scale',f,(1,1,k))
 for f in range(771,1025):
  eye=carriage_eye(f)
  depth=sample(f,[(771,-.056),(960,-.056),(965,-.071),(969,-.298)])
  k=(depth-eye.y)/(-.018-eye.y)
  mid,top,w,h=[sample(f,[(q[0],q[j]) for q in cases]) for j in range(1,5)]
  u=sample(f,[(771,1232),(848,1234),(946,1234),(967,1229),(978,1226),(988,1220),(1005,1221),(1024,1220)])
  v=sample(f,[(771,1019),(848,1019),(946,1019),(967,1024),(978,1032),(988,1046),(1005,1051),(1013,1051),(1024,1053)])
  start=Vector((mid+(u-938)*w/1584,-.018,top-(v-136)*h/1050))
  key(image,'location',f,eye+(start-eye)*k)
  key(image,'scale',f,(w*k/1584,1,h*k/1050))
