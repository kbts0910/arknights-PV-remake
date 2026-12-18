"""Contour keys for the head, collar, coat, trailing sash and legs.
The coordinates belong to a small 624 x 860 working field, following the head.
All paths can be edited here. The matte drawings contain no background colour."""
from .figure import *
MATERIAL=A/'shapes';MATERIAL.mkdir(exist_ok=True)
def fill(paths,cuts=()):
 p=np.zeros((H,W),'uint8')
 for seq,value in ((paths,255),(cuts,0)):
  for part in seq:
   c.fillPoly(p,[np.rint(np.asarray(part)*8.).astype('int32')],value,lineType=c.LINE_AA,shift=3)
 return p
def hair(n):
 q,cut=raw(n)
 g=q[:,:,1].astype('float32')
 # Both curls, hair pins and the small free ends against the sky.
 inside=c.GaussianBlur(c.resize(g[:174,296:327],(1,174)),(1,17),3.)[:,0]
 Y,X=np.indices((H,W))
 center=np.clip(inside[np.minimum(173,Y)],27.,45.)
 bright=unit(1.-(g-center)/(36. if n<4861 else 49.))
 p=u8(unit((bright-.07)/.85)*255.)
 p[(Y<20)|(Y>=146)|(X<222)|(X>407)]=0
 p[cut>0]=0
 # Remove cloud specks. Keep the curls detached from the hood.
 f=c.connectedComponentsWithStats((p>86).astype('uint8'))
 keep=f[2][:,c.CC_STAT_AREA]>=5;keep[0]=0
 ready=c.dilate(keep[f[1]].astype('uint8'),np.ones((2,2),'uint8'))
 p*=ready
 cage=fill([[(307,15),(326,15),(347,32),(354,45),(386,30),(381,49),(363,67),(395,83),(395,116),
  (368,130),(346,131),(331,139),(286,139),(263,129),(234,117),(229,87),(255,67),
  (243,54),(242,37),(271,41),(283,38),(294,24)]])
 p=c.min(p,cage)
 # Draw in the hidden underside of the head under the ornamental S.
 under=fill([[(275,78),(311,32),(339,65),(345,106),(322,127),(286,118)]])
 p=c.max(p,under)
 f=c.connectedComponentsWithStats((p>86).astype('uint8'))
 keep=f[2][:,c.CC_STAT_AREA]>=56;keep[0]=0
 p*=c.dilate(keep[f[1]].astype('uint8'),np.ones((3,3),'uint8'))
 return p
POSES=[4848,4850,4852,4854,4855,4857,4865,4866,4868,4870,4872,4874]
def draw_hair():
 # Extract only the cut silhouettes. A few details of the collar, which
 # are separate from the hair, are covered by the following layers.
 a=POSES
 strips=[]
 for n in a:
  p=hair(n);q=p[13:150,209:420].copy()
  c.putText(q,str(n),(4,29),0,.4,159,1,c.LINE_AA)
  strips.append(q);save(MATERIAL/f'curls_{n}.png',p[13:150,209:420])
 save(S/'curls.jpg',np.vstack([np.hstack(strips[i:i+4]) for i in range(0,len(strips),4)]))
def line(n,nodes):
 z=np.array(nodes,float);return curve(z[:,0],z[:,1:],axis=0)(np.clip(n,z[0,0],z[-1,0]))
def key_pose(n):
 # Each side of the coat has different volume. Cadence of the hem is slower
 # than the tip of the free strap, which swings under the left sleeve.
 n=number(n)+sum(k<=4855 for k in HOLD)
 reach,bill,drift,tug=map(float,line(n,[
  (4811,8,-24,18,17),(4823,9,-6,14,6),(4833,6,24,11,14),
  (4842,20,17,17,10),(4848,11,6,10,4),(4855,0,0,0,-2),
  (4860,8,1,-5,-8),(4866,18,-3,9,2),(4871,8,-7,17,8),(4876,0,-9,3,6),(4883,-4,-17,-10,0)]))
 return reach,bill,drift,tug
def wind(n):
 # Shifts at each height on the left and right sides, in the head frame.
 # The last camera rise changes the pitch of the shoulders. The sleeve
 # swings into the body first, then the loose strap follows.
 post=number(n)+2 if n>=4861 else n
 if n>=4883:post=4882
 heights=[0,115,135,155,175,193,213,231,250,269,288,307,326,345,364,383,402,455,515,600,800]
 fronts=line(post,[
 (4860,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0),
 (4866,0,0,2,2,0,5,0,5,11,9,4,3,3,4,5,6,4,0,0,0,0),
 (4871,0,0,4,1,0,8,3,10,14,15,21,16,7,9,7,6,4,0,0,0,0),
 (4874,0,0,4,1,6,8,2,18,23,26,27,19,9,9,9,8,6,4,0,0,0),
 (4877,0,0,0,6,15,12,11,22,26,30,38,33,11,21,21,19,15,12,7,3,0),
 (4879,0,0,1,6,20,11,16,29,28,42,48,38,48,44,42,43,39,27,18,6,0),
 (4882,0,0,2,3,19,8,13,35,37,49,57,57,90,69,57,49,35,26,16,10,0)])
 backs=line(post,[
 (4860,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0),
 (4866,0,0,2,0,-1,0,3,5,5,3,-2,1,1,0,0,0,0,0,0,0,0),
 (4871,0,0,6,2,-3,2,9,12,10,11,9,8,11,9,9,3,4,2,0,0,0),
 (4875,0,0,8,2,-4,2,14,16,9,17,18,12,14,11,8,2,5,3,0,0,0),
 (4877,0,0,9,3,-2,4,18,17,11,18,23,14,22,18,5,7,5,4,3,0,0),
 (4880,0,0,11,4,-1,3,20,19,10,15,31,20,7,2,-2,10,13,7,4,0,0),
 (4882,0,0,9,4,-4,1,13,23,3,8,20,17,26,8,-3,5,14,9,5,3,0)])
 def paint(paths):
  final=[]
  for q in paths:
   verts=np.array(q,float)
   x,y=verts.T
   weight=ease(x,195.,397.)
   x+=np.interp(y,heights,fronts)*(1.-weight)+np.interp(y,heights,backs)*weight
   final.append(verts)
  return fill(final)
 return paint
def pieces(n):
 dl,tip,db,dh=key_pose(n)
 stencil=wind(n) if n>=4861 else fill
 a={}
 # Neck and paired spikes of the raised collar. High collar is moved by
 # the wind with a small lag relative to the head.
 a['Neck']=stencil([[(291,100),(334,100),(331,137),(355,142),(299,169),(292,143)]])
 a['Collar']=stencil([[(245,134),(261,132+dh*.35),(289,136),(335,141),(371,130-dh*.28),(347,145),(367,150),
   (377,157),(391,185),(380,201),(337,194),(272,192),(235,172),(239,143),(279,142)],
  [(234,159),(198,171),(172,179),(179,203),(196,214),(215,238),(284,193)]])
 # Paired broad cloak panels, split for independent drawing and light.
 a['Mantle']=stencil([[(258,160),(308,144),(358,148),(374,156),(386,185),(396,198),(389,207),(402,225),(399,234),
   (403,263),(420,286),(412,282),(446+db,320),(456+db,345),(449+db,362),(429+db,374),(430,401),(413,396),
   (423,421),(404,446),(354,473),(312,484),(149,462),(166+dl*.6,412),(154+dl,396),(122+dl,358),(137+dl,303),
   (164+dl*.76,258),(205,220),(179,194),(169+dl*.64,173),(214,168),(237,161)]])
 a['Sleeve']=stencil([[(226,243),(187+dl,230),(171+dl,249),(128+dl,282),(113+dl,304),(79+dl,318),(62+dl,332),
   (50+dl,354),(53+dl,391),(67+dl,419),(80+dl,396),(89+dl,390),(91+dl,394),(111+dl,386),
   (119+dl,370),(113+dl,350),(131+dl,358),(166+dl,383),(202+dl,353)]])
 a['Strap']=stencil([[(58+dl,355),(49+dl,379),(52+dl,405),(66+dl+tip*.18,427),(96+tip*.69,462),(119+tip,483+db*.34),
  (98+tip*.56,453),(77+dl+tip*.35,429),(68+dl,412),(77+dl,388),(76+dl,359)]])
 a['Tie']=stencil([[(423+db,343),(443+db,386),(467+db,401),(479+db,412),(476+db,448),(461+db,471),
  (469+db,441),(472+db,412),(463+db,407),(439+db,393),(421+db,372)],
  [(389,268),(416+db,285),(437+db,295),(458+db,310),(419+db,289),(405,289)]])
 a['Skirt']=stencil([[(184+dl,383),(389,351),(430+db,428),(465+db,464),(448+db,456),(487+db,505),(459+db,495),
   (474+db,526),(435+db,514),(424+db,491),(426+db,523),(409+db,513),(393+db,563),(370+db,538),(352+db,590),
   (340+db,577),(316+db,617),(313+db,604),(285+db,638),(267+db,618),(249+db,642),(250+db,603),(220+db,621),
   (244+db,584),(183+db,620),(192+db,594),(130+db,620),(164+db,580),(89+db,610),(143+db,548),(105+db,568),
   (143+db,513),(121+db,526),(139+db,499),(130+db,502),(158+dl,458),(151+dl,437),(171+dl,410)]])
 a['Legs']=stencil([[(245,514),(296,514),(291,670),(282,802),(245,799),(258,672)],
   [(308,518),(362,512),(357,651),(339,773),(300,768),(318,665)]])
 return a
def inspect():
 patches=[]
 for n in [4833,4842,4849,4855,4861,4867,4870,4873,4876,4878,4880,4882]:
  mask=np.maximum.reduce(list(pieces(n).values()))
  f=drawing(n)
  q=c.cvtColor(f,c.COLOR_GRAY2BGR)
  paths=c.findContours(mask,c.RETR_EXTERNAL,c.CHAIN_APPROX_SIMPLE)[0]
  c.drawContours(q,paths,-1,(80,220,240),2,c.LINE_AA)
  c.putText(q,str(n),(11,92),0,1.3,(70,99,234),2)
  patches.append(fit(q[:650,:509],.6))
 save(S/'cloak.jpg',np.vstack([np.hstack(patches[i:i+4]) for i in range(0,len(patches),4)]))
if __name__=='__main__':draw_hair();inspect()
