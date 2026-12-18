"""Independent glints and obscured edge of the cuff."""
from pigment import *
from rig import *
def build():
 plan=Plan()
 knots=[4328,4332,4337,4340,4346,4352,4358,4365,4372,4375,4378]
 def pocket(tag,center,color,density,radii,angle,start,end,depth):
  x,y=rectmap((0,0,312,264))
  a=np.deg2rad(angle)
  dx=(x-156.)*np.cos(a)-(y-132.)*np.sin(a)
  dy=(x-156.)*np.sin(a)+(y-132.)*np.cos(a)
  rad=np.sqrt((dx/radii[0])**2+(dy/radii[1])**2)
  alpha=.84*fade(rad,1.55,.5)+.16*np.exp(-.56*rad**2)
  asset=save(tag,paint(U(color),alpha))
  keys=[]
  for n in range(start,end+1):
   u=freeze(n)
   px,py=(np.interp(u,knots,p) for p in center)
   opacity=np.interp(u,knots,density)
   keys.append(affinekey(n,chain(local('A',n),move(px-156.,py-132.)),opacity))
  plan.place(tag,asset,depth,keys,role='ember')
 pocket('A.Flare.Cuff',[
 [1437,1434,1424,1416,1412,1404,1391,1377,1364,1353,1349],
 [601,603,610,616,622,629,644,651,668,675,680]],(251,250,254),
 [.97,.97,.95,.92,.91,.88,.77,.58,.24,.16,.1],(63,34),34,4328,4378,5.82)
 pocket('A.Flare.Slate',[[1281]*11,[749]*11],(62,65,71),
 [.84,.78,.63,.5,.43,.29,.21,.0,.0,.0,.0],(38,19),.0,4328,4365,5.85)
 pocket('A.Flare.Edge',[[1272]*11,[747]*11],(250,249,254),
 [.0,.0,.0,.0,.0,.0,.0,.22,.64,.77,.8],(42,21),13.,4358,4378,5.86)
 plan.finish('glints')
if __name__=='__main__':build()
