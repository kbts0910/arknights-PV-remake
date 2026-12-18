"""Multiplane sunset. Rebuild distant sky, moving photosphere, hollow ridges,
low-lying mist, seven groves and the wide field. Coordinates use global HD pixels."""
from planet import *
LAND=D/'relief'
LAND.mkdir(exist_ok=True)
# Traced in the reference exposure. The right hand slope eclipses the sun
# at the same point throughout, independently of the sinking disc.
BORDERS={
 'NorthernCap': [(0,610),(157,580),(238,550),(371,511),(417,493),(462,483),(504,470),(527,457),(544,446),(562,434),(588,447),(609,441),(623,445),(658,481),(682,527),(713,531),(748,568),(762,577),(786,580),(829,615),(887,663),(1040,779),(1920,852)],
 'WestRidge':[(0,589),(47,584),(94,578),(145,582),(168,573),(202,550),(240,542),(269,533),(301,535),(326,545),(374,508),(398,495),(432,478),(453,486),(493,494),(507,496),(522,514),(543,515),(570,548),(578,554),(612,547),(640,556),(673,575),(686,589),(711,600),(737,632),(774,663),(831,685),(920,717),(1115,752),(1920,904)],
 'LowPass': [(0,765),(427,728),(681,652),(736,633),(756,613),(779,599),(816,594),(834,587),(863,606),(887,618),(914,610),(947,590),(970,580),(1006,581),(1039,568),(1065,568),(1090,605),(1108,612),(1135,634),(1186,654),(1210,661),(1251,651),(1268,670),(1317,694),(1363,690),(1398,698),(1436,715),(1556,750),(1920,817)],
 'EastRidge':[(0,850),(1296,783),(1378,747),(1417,711),(1449,697),(1469,691),(1481,687),(1491,683),(1502,677),(1513,672.8),(1522,675.3),(1532,679.4),(1544,682.7),(1556,687.5),(1581,694),(1604,687),(1638,668),(1699,652),(1732,626),(1762,616),(1805,590),(1834,566),(1875,559),(1902,566),(1920,565)],
 'NearHill':[(0,734),(127,726),(280,729),(446,702),(686,711),(788,706),(964,719),(1104,717),(1216,737),(1357,769),(1454,746),(1538,737),(1626,729),(1693,731),(1739,724),(1830,670),(1904,639),(1920,634)],
 'Field':[(0,753),(180,727),(356,724),(560,743),(769,765),(1023,754),(1382,785),(1589,769),(1730,776),(1855,770),(1920,764)]}
MOTION={'NorthernCap':.0768,'WestRidge':.0761,'LowPass':.054,'EastRidge':.0761,'NearHill':.328,'Field':4.92}
BLUR={'NorthernCap':1.9,'WestRidge':1.57,'LowPass':2.,'EastRidge':1.62,'NearHill':7.2,'Field':11.}
GROVES={
 'AlderWest':('Alder',[(346,696),(358,677),(387,677),(420,688),(457,682),(510,695),(547,704),(545,721),(511,725),(457,746),(396,738),(358,722)]),
 'AlderWestShadow':('Alder',[(352,730),(421,721),(475,734),(512,731),(617,768),(595,807),(482,793),(388,779)]),
 'AlderCentre':('AlderMid',[(581,724),(620,710),(701,708),(739,719),(719,752),(638,767),(615,748),(577,742)]),
 'AlderLow':('AlderMid',[(729,765),(772,754),(803,742),(818,732),(847,747),(885,753),(914,781),(874,804),(764,808)]),
 'AlderRill':('Alder',[(874,701),(902,690),(925,699),(929,719),(891,722),(871,710)]),
 'AlderEast':('AlderEast',[(1274,776),(1314,745),(1354,730),(1410,743),(1459,758),(1465,792),(1367,802),(1312,796)]),
 'AlderFar':('Alder',[(1088,704),(1134,691),(1192,705),(1210,723),(1126,730),(1090,713)])}
def skyline(name,x):
 a=np.array(BORDERS[name])
 return np.interp(x,a[:,0],a[:,1]).astype('float32')
def patched():
 main=read(R/'OpenField.png').copy()
 # Reclaim the top and bottom of the picture in unexposed rows.
 main[:3]=main[3];main[-5:]=main[-6]
 # Exclude airborne particles before using the surface as a background.
 a=main[275:574,1075:1840].astype('float32')
 v,u=np.indices(a.shape[:2],dtype='float32');v+=407.;u+=1075.
 image=a[:,:,1]*.49+a[:,:,2]*.51
 op=c.morphologyEx(image,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(13,9)))
 envelope=np.minimum(skyline('LowPass',u),skyline('EastRidge',u))
 # Never remove the mountain beneath the sun. A broad inpaint would
 # replace the soft ridge transition with an artificial angular dark step.
 ink=(op-image>5.8)&(v<envelope+3.)&(v>474.)
 labels,index,stats,_=c.connectedComponentsWithStats(ink.astype('uint8'),8)
 gate=np.zeros(ink.shape,'uint8')
 for j,(x,y,w,h,s) in enumerate(stats):
  if not j or w>24 or h>15 or s>138:continue
  sl=np.s_[y:y+h,x:x+w]
  if np.max((op[sl]-image[sl])*(index[sl]==j))<9.6:continue
  gate[sl][index[sl]==j]=1
 gate=c.dilate(gate,c.getStructuringElement(c.MORPH_ELLIPSE,(5,5)))
 ref=underfill(u8(a),gate)
 main[275:574,1075:1840]=ref
 return main
def groves(st,src):
 plate=src.copy()
 for i,(name,(track,pts)) in enumerate(GROVES.items()):
  verts=curve(pts)
  x,y=np.floor(verts.min(0)).astype(int)-7
  r,b=np.ceil(verts.max(0)).astype(int)+8
  bg=plate[y-132:b-132,x:r]
  w=poly(verts,1.93,bg.shape[:2],(x,y))
  low=weighted(bg,1.-w,4,(12.,8.,4.,2.68,1.4))
  # Put back the short rough brushwork in the clumps of trees.
  clean=u8(bg*(1.-w[...,None])+low*w[...,None])
  lay=shade(tint(bg),tint(clean),fade(w,.01,.13),bias=4.6,threshold=.68)
  cel(st,name,lay,9.8+.08*i,(int(x),int(y),int(r),int(b)),camera()[track])
  plate[y-132:b-132,x:r]=clean
 return plate
def extend(rgb,mask):
 # Extrapolate under the next ridge, with no black fringe on moving edges.
 low=weighted(rgb,mask.astype('float32'),8,(21.,9.,4.2,1.62,.58))
 return np.where(mask[:,:,None],rgb,low)
def lamp(st):
 v,u=np.indices((263,263),dtype='float32')
 radius=np.hypot(u-131.,v-131.)
 for i,(name,dist,trans,bgr) in enumerate([
  ('InnerDisc',[0.,23.,29.,36.,46.,55.,65.,75.,93.],[1.,1.,1.,.986,.672,.324,.106,.027,0.],[15,178,225]),
  ('InnerHalo',[0.,47.,54.,64.,78.,106.,130.],[.36,.28,.23,.153,.068,.014,0.],[2,93,237])]):
  a=PchipInterpolator(dist,trans)(np.clip(radius,dist[0],dist[-1]))
  alpha=u8(255.*a)
  paint=np.dstack([np.broadcast_to(np.uint8(bgr),(263,263,3)),alpha])
  keys=[]
  for n in range(SCENERY,5619):
   x,y,r=position(n)
   s=r/49.6
   keys.append([n,x-131*s,y-131*s,s,1.,0.])
  st.track(name,save(LAND/(name+'.png'),paint),2.62-.16*i,keys)
def cloud_details(st,sky):
 # Three independently removable clouds. Their edges are bright ochre
 # against the higher, muted red atmosphere.
 for j,(tag,box) in enumerate([('CloudCrown',(1070,226,1804,532)),('CloudWest',(0,132,628,430)),('CloudMid',(651,160,1088,493))]):
  x,t,r,b=box
  a=sky[t-132:b-132,x:r]
  v,u=np.indices(a.shape[:2],dtype='float32')
  weight=fade(np.minimum(v,b-t-1-v),1.,44.)*fade(np.minimum(u,r-x-1-u),0.,44.)
  energy=a[:,:,2].astype('float32')*.34+a[:,:,1]*.66
  cleaned=c.morphologyEx(energy,c.MORPH_OPEN,c.getStructuringElement(c.MORPH_ELLIPSE,(25,19)))
  hit=fade(energy-cleaned,1.4,8.6)*weight
  support=blur(hit,2.8)
  under=blur(a,7.8)
  alpha=unit(np.maximum(hit,support)*1.16)
  new=u8(a+(under.astype('float32')-a)*alpha[:,:,None])
  cloud=shade(tint(a),tint(new),unit(alpha*7.),bias=2.1,threshold=.77)
  cel(st,tag,cloud,2.03+.04*j,box,0.)
  sky[t-132:b-132,x:r]=new
def terrain(st,src):
 h,w=src.shape[:2]
 x=np.arange(w,dtype='float32')
 y=np.arange(132,h+132,dtype='float32')[:,None]
 layers=list(BORDERS)
 z=np.zeros((h,w),dtype='int8')
 gates=[]
 for i,name in enumerate(layers):
  top=skyline(name,x)[None,:]
  edge=y-top
  weight=fade(edge,-BLUR[name]*1.95,BLUR[name]*1.95)
  if name=='EastRidge':
   warm=fade(abs(x-1512.),125.,58.)[None,:]
   weight=weight*(1.-warm)+warm*fade(edge,-4.35,5.8)
  gates.append(weight)
  z[weight>.5]=i+1
 # Upper sky kept clear of the solar trajectory and crow flock.
 keep=z==0
 r0=np.hypot(x-1491.,y-648.)
 sky=extend(src,keep&(r0>92.))
 w0=fade(r0,158.,84.)
 hue=np.float32([4.,49.,184.])
 sky=u8(sky+(hue-sky)*w0[:,:,None])
 cloud_details(st,sky)
 # Provide three texels of overlap at all edges of the camera gate.
 sky=c.copyMakeBorder(tint(sky),3,3,3,3,c.BORDER_REPLICATE)
 st.still('Atmosphere',save(LAND/'Atmosphere.png',sky),1.85,SCENERY,5618,-3,129)
 lamp(st)
 tiles=[]
 for i,name in enumerate(layers):
  print('ridge',name,flush=True)
  gate=gates[i]
  known=(z==i+1)
  mask=gate.copy()
  # Only the top few rows of the occluded ink can become exposed in this shot.
  overlap=np.maximum.reduce(gates[i+1:]) if i+1<len(gates) else np.zeros_like(mask)
  visible=(overlap<.9).astype('uint8')
  bounds=c.dilate(visible,np.ones((53,61),'uint8'))
  mask*=bounds
  # Recover the edge colour itself at the active surface. In particular the
  # downstream hill crosses the bottom part of the sun.
  keep=known|(gate>.12)&(overlap<.96)
  paint=extend(src,keep)
  if name=='EastRidge':
   dist=y-skyline(name,x)[None,:]
   cond=fade(r0,119.,50.)*fade(abs(dist),13.,2.)
   # Estimate the unlit foreground value without baking the yellow rim onto the crest.
   p=paint.copy()
   p[:-7]=paint[7:]
   paint=u8(paint+(p.astype('float32')-paint)*cond[:,:,None]*.56)
  picture=np.dstack([tint(paint),u8(mask*255.)])
  d=62 if name=='Field' else 9
  picture=c.copyMakeBorder(picture,d,d,d,d,c.BORDER_REPLICATE)
  cel(st,name,picture,3.3+i*.85,(-d,132-d,w+d,948+d),MOTION[name])
  tiles.append(fit(u8(paint*mask[:,:,None]*1.48),.217))
 save(R/'Peaks.jpg',np.vstack([np.hstack(tiles[i:i+2]) for i in (0,2,4)]))
 np.savez_compressed(D/'heights.npz',order=z,**{k:skyline(k,x) for k in layers})
def build():
 st=stack(LAND)
 a=patched()
 clean=groves(st,a)
 terrain(st,clean)
 st.dump()
 sc=Scene([LAND/'layers.json',SURFACE/'layers.json'],0,1080)
 pairs=[]
 for n in [5377,5411,5450,5495,5516,5558]:
  im=sc.render(n)
  a=shot(n)
  save(R/(f'Unlit_{n}.jpg'),im[132:948])
  pairs.append(fit(np.hstack([a,im[132:948]]),.28))
 save(R/'Unlit.jpg',np.vstack(pairs))
 print('Relief done',len(st.layers),flush=True)
if __name__=='__main__':build()
