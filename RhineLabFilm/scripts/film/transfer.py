"""C-023. Each character rises through a moving gate. The second line
appears under a travelling matte, then a wax pencil circles SUBJECT."""
section('08    Incident overlay')
cover=group('Warning plane',960,540,3000)
scale=(cam.location.z-3000)/cam.location.z;cover.scale=(scale,scale,.2)
sign=group('Title safe',-960,-540,0,cover)
letterbox(146,146,sign)
m=flat('Terminal on black','000000')
for f in (7551,7560,7582):show(plate('Sync loss',-10,-10,1940,1100,m,-15,sign),(f,f))
letter='fff9fa'
def mask(name,axis,lo0,hi0):
 m,t,out=shader(name,letter)
 co=node(t,'TexCoord',-1700,325).outputs['Window']
 x=sep(t,co,axis,-1400,225)
 a=mathnode(t,'GREATER_THAN',x,variable(t,lo0,'Entry',-1390,-179),-940,440)
 d=mathnode(t,'LESS_THAN',x,variable(t,hi0,'Exit',-1390,-448),-940,110)
 return m,t,mathnode(t,'MULTIPLY',a,d,-640,188)
def labelmat():
 m,t,out=mask('Scroll gate',1,1-331/1080,1-293/1080)
 u=sep(t,node(t,'TexCoord',-1670,837).outputs['Window'],0,-1390,809)
 p=mathnode(t,'GREATER_THAN',u,variable(t,[(f,(1644-w*.5+1)/1920) for f,w in bounds],'Width',-1390,1072),-994,811)
 lighting(m,t,mathnode(t,'MULTIPLY',p,out,-374,-73));return m
bounds=[(7488,.01),(7489,4),(7490,22),(7491,66),(7492,120),(7493,161),(7494,192),(7496,232),(7498,260),(7500,280),(7502,294),(7504,304),(7506,312),(7508,318),(7512,323),(7514,323)]
name=group('RHINE LAB.LLC.',p=sign)
left=tile('Flag end',1644,312,2.8,41,letter,2,name)
right=tile('Flag end',1644,312,2.8,41,letter,2,name)
for f,w in bounds:
 shift(left,f,1644-w*.5,312);shift(right,f,1644+w*.5,312)
for y in (292.5,331.5):
 line=tile('Rule',1644,y,1,2.62,letter,2.2,name)
 for f,w in bounds:size(line,f,w,1,1)
faces['DataBold']=b.data.fonts.load(str(root/'assets/private/ariblk.ttf'))
flags='RHINELAB.LLC.'
xs=[1493,1520,1549,1563,1591,1627,1649,1677,1703,1715,1738,1761,1787]
widths=[24,23,8,23,21,19,25,22,7,19,19,23,8]
stamp=[7493,7495,7498,7501,7505,7512,7515,7519,7524,7526,7530,7533,7538]
lab=labelmat()
for k,x,w,a in zip(flags,xs,widths,stamp):
 y,h=(317,7) if k=='.' else (300,24)
 o=text(k,x,y,w,h,lab,3,name,'DataBold')
 x0,y0=o.location.x,-o.location.y
 for f,u in [(a-1,5.4),(a,.94),(a+1,.43),(a+2,0)]:shift(o,f,x0,y0+u*h)
visibility(name,(7489,7656))
target=group('Transfer / status',p=sign)
wipe=[(7490,1798),(7491,1770),(7492,1729),(7493,1673),(7494,1612),(7495,1555),(7496,1506),(7497,1464),(7498,1429),(7499,1398),(7500,1372),(7501,1348),(7502,1327),(7503,1308),(7504,1290),(7505,1275),(7507,1246),(7510,1213),(7514,1180),(7521,1142),(7536,1109),(7551,1108)]
gate=plate('Sliding shutter',0,385,1,65,m,2,target)
for f,x in wipe+[(7552,1108),(7553,1262)]:
 shift(gate,f,x,385);size(gate,f,1815-x,1,1)
m1,t1,alpha1=mask('Wipe',0,[(f,x/1920) for f,x in wipe],1815/1920)
lighting(m1,t1,alpha1)
t1.nodes['Emission'].inputs[0].default_value=col('eaeaea')
o=text('TRANSFERRED THE SUBJECT',1336.5,406.2,443.2,23,m1,4,target,'Normal')
literal=o.data.body
centers=[1345,1365.5,1386.5,1410,1431,1450.5,1469.5,1488.5,1507.5,1527.5,1549,1578,1600,1621,1648,1669,1691,1706.5,1726,1747,1770]
latin_layout[literal]=['Normal',36.49,36.25,969,*[x+960 for x in centers]]
# Centers are in full-frame display coordinates. Geometry is local to the text.
tune_latin(o,'',literal,0)
o.data.offset=-.0051
visibility(target,(7490,7656))
mark=group('Grease pencil',1673,418,6,sign)
path=[(1705,355),(1692,359),(1663,373),(1643,389),(1631,401),(1621,409),(1617,430),(1624,447),(1642,456),(1665,458),(1692,456),(1725,448),(1754,434),(1773,416),(1778,401),(1771,389),(1757,381),(1732,376),(1700,376),(1666,382),(1643,390),(1623,403)]
def path_samples():
 pts=[]
 for j in range(len(path)-1):
  a,b0,c,d=[Vector(path[max(0,min(len(path)-1,k))]) for k in (j-1,j,j+1,j+2)]
  for i in range(6):
   u=i/6
   q=b0+(c-a)*(.5*u)+(2*a-5*b0+4*c-d)*(.5*u*u)+(-a+3*b0-3*c+d)*(.5*u*u*u)
   pts.append((q.x-1673,q.y-418))
 return pts
for j,width in enumerate([4.6,1.6]):
 q=stroke('Vermilion',path_samples(),'b40920' if j==0 else 'ad1527',width,j+.4,mark)
 for i,k in enumerate(q.data.splines[0].points):
  k.radius=.22+.83*min(1,i/21)+.12*sin(i*.147)
 q.location.x+=j*1.45;q.location.y-=j*.52
 for f,end in [(7503,.0001),(7504,.062),(7505,.194),(7506,.312),(7507,.51),(7508,.61),(7510,.752),(7512,.923),(7514,1)]:key(q.data,'bevel_factor_end',f,end)
visibility(mark,(7504,7656))
def paperwipe():
 m,t,out=shader('Salt / tape')
 co=node(t,'TexCoord',-1710,100).outputs['Window']
 gr=node(t,'VectorMath',-1470,118);gr.operation='MULTIPLY';wire(t,co,gr.inputs[0]);gr.inputs[1].default_value=(5.41,3.1,1)
 n=image(t,'film/surfaces/salt.png',gr.outputs[0],-1150,167);n.extension='REPEAT'
 u=sep(t,co,0,-1320,485);v=sep(t,co,1,-1320,812)
 q=mathnode(t,'SUBTRACT',u,mathnode(t,'MULTIPLY',v,1.88,-1040,822),-805,624)
 hot=mathnode(t,'SINE',mathnode(t,'MULTIPLY',q,26,-594,611),0,-359,655)
 d=mathnode(t,'GREATER_THAN',n.outputs[0],.204,-654,222)
 wire(t,mix(t,mathnode(t,'MULTIPLY',hot,d,-88,236),col('fcf9f7'),col('151314')),out)
 return m
stripsm=paperwipe()
for y in (482,505,526,547):
 o=tile('Redacted',1648,y,1,10.7,stripsm,5,sign)
 for f,w0 in [(7514,.01),(7515,9),(7516,23),(7517,43),(7518,75),(7519,109),(7520,142),(7521,169),(7522,194),(7523,215),(7524,231),(7525,247),(7526,261),(7528,285),(7530,303),(7532,319),(7534,331),(7536,335)]:size(o,f,w0,1,1)
 show(o,(7515,7656))
tag(7439,'Shadow');tag(7490,'Transferred');tag(7526,'Splice');tag(7553,'Reverse')
