"""Painted objects at several depths. Artwork is restricted to hand-lettered
object contours. The fitted transforms are registered at the original exposure.
"""
from stage import *
def cut(st,pics,name,z,points,ax,ref=1124,edge=1.4,extra=None):
 im=pics[ref]
 x,y,w,h=c.boundingRect(np.int32(points))
 pad=int(6+edge*2)
 x=max(0,x-pad);y=max(0,y-pad)
 b=im[y:y+h+pad*2,x:x+w+pad*2].copy()
 a=matte(b,np.int32(points)-[x,y],edge)
 if extra is not None:b,a=extra(b,a,x,y)
 if name in ('WestRubble','NearSnowBank','NearDarkRock'):
  u,v=coords(b.shape)
  if name=='WestRubble':a*=ramp(u/58.)
  if name=='NearSnowBank':
   k=(b[:,:,1]>37)&(v>52)
   clean=c.medianBlur(b,11)
   b[k]=clean[k]
   a*=ramp((u-8.)/41.)
  if name=='NearDarkRock':a*=ramp((u+v*.17)/47.)
 # Local rough pigments stand up to both resampling and the night grade.
 fine=b.astype('float32')-c.GaussianBlur(b,(7,7),1.6)
 seed=sum(map(ord,name))
 rng=np.random.default_rng(seed)
 tone=b.astype('float32')+fine*.09+rng.standard_normal(a.shape,dtype=np.float32)[:,:,None]*.61
 if name in ('EastDrift','BuriedBlade'):
  # Carry the textures and the silhouette beyond the right side during
  # pre-roll, when the lens is wider than on the reference exposure.
  h,w=a.shape
  u,v=coords((h,w+62))
  extra=np.maximum(0.,u-w+1.)
  slope=1.18 if name=='BuriedBlade' else .025
  u-=extra*1.18
  v+=slope*extra
  tone=c.remap(tone,u,v,c.INTER_LINEAR,borderMode=c.BORDER_REFLECT_101)
  a=c.remap(a,u,v,c.INTER_LINEAR,borderMode=c.BORDER_CONSTANT)
 tx,ty,s=pose(ref,ax)
 x0=(x-tx)/s;y0=(y-ty)/s
 keys=[]
 for n in sorted(set([FIRST,LAST]+[j for k in HOLDS for j in (k-1,k)])):
  u,v,k=pose(n,ax,x0,y0)
  keys.append([n,u,v,k/s,1.,0.])
 st.track(name,rgba(tone,a),z,keys)

def materials(st,f):
 cut(st,f,'HalfBuriedCross',8.8,[(821,435),(823,431),(835,431),(842,438),(853,483),(877,574),(897,662),(912,729),(883,732),(873,656),(851,560),(839,507)],-1.196,edge=.83)
 cut(st,f,'CrossArm',8.93,[(774,509),(776,505),(864,518),(933,529),(932,545),(856,535),(775,523)],-1.196,edge=.93)
 cut(st,f,'FrostSlab',7.1,[(1124,630),(1140,612),(1155,607),(1212,612),(1287,642),(1356,654),(1447,666),(1449,691),(1439,722),(1301,726),(1142,700)],-1.056,edge=1.87)
 cut(st,f,'BrokenShaft',10.2,[(997,672),(1120,639),(1127,632),(1288,574),(1293,585),(1132,642),(1126,651),(1002,690)],-1.012,edge=1.45)
 cut(st,f,'SnowPeak',9.2,[(693,712),(702,679),(715,660),(736,638),(743,615),(750,604),(766,600),(781,580),(795,574),(817,583),(842,610),(861,644),(881,669),(894,692),(887,713),(878,725),(849,742),(791,739),(750,724),(723,718)],-1.416,edge=1.09)
 cut(st,f,'NearStone',8.2,[(502,682),(519,638),(548,620),(571,616),(615,632),(649,648),(665,671),(644,706),(563,712),(523,703)],-1.145,ref=1164,edge=1.43)
 cut(st,f,'BentMarker',7.05,[(1541,702),(1565,664),(1583,644),(1598,647),(1608,664),(1637,676),(1647,703),(1702,711),(1698,731),(1613,745)],-1.062,edge=1.51)
 cut(st,f,'ScreeEast',8.5,[(1370,720),(1393,704),(1448,698),(1468,684),(1490,681),(1513,689),(1530,679),(1555,679),(1582,681),(1600,691),(1617,716),(1685,741),(1648,769),(1450,773),(1412,754)],-1.053)
 cut(st,f,'ScreeHollow',10.5,[(1033,712),(1050,696),(1076,670),(1120,651),(1127,633),(1147,636),(1164,645),(1175,661),(1194,666),(1211,663),(1228,678),(1271,706),(1254,739),(1102,742)],-1.062)
 cut(st,f,'RoundStone',10.65,[(1117,728),(1148,710),(1202,698),(1212,692),(1229,685),(1240,684),(1249,678),(1262,680),(1277,691),(1289,715),(1287,739),(1233,751),(1134,744)],-1.065)
 cut(st,f,'SnowMask',11.2,[(1278,738),(1304,713),(1315,695),(1336,692),(1355,671),(1374,670),(1391,676),(1404,686),(1412,708),(1437,745),(1420,752),(1361,752)],-1.489,edge=.94)
 cut(st,f,'BuriedBlade',9.35,[(1744,746),(1849,600),(1859,591),(1834,578),(1838,573),(1869,590),(1881,586),(1919,527),(1919,571),(1881,608),(1906,622),(1907,631),(1877,614),(1792,721),(1774,742)],-1.314,edge=1.2)
 cut(st,f,'EastDrift',11.1,[(1488,766),(1544,730),(1579,737),(1648,741),(1683,737),(1704,719),(1744,707),(1757,724),(1805,701),(1867,700),(1889,719),(1919,704),(1919,807),(1687,801),(1576,795)],-1.12,edge=2.5)
 cut(st,f,'FrozenChips',11.35,[(886,732),(919,700),(928,696),(956,694),(973,705),(991,707),(1030,693),(1052,700),(1074,715),(1096,723),(1123,723),(1146,718),(1191,725),(1219,732),(1334,740),(1357,751),(1376,744),(1477,749),(1511,732),(1579,738),(1617,760),(1582,782),(1420,785),(1282,769),(1153,773),(1021,761),(936,754)],-1.35,edge=1.09)
 cut(st,f,'StoneSkirt',10.8,[(598,720),(601,692),(618,693),(639,685),(662,692),(683,700),(710,702),(723,692),(739,693),(754,709),(776,715),(789,708),(810,710),(837,722),(855,735),(879,720),(893,725),(909,737),(903,755),(807,748),(715,733),(619,745)],-1.42,edge=1.3)
def floor(st,f):
 rng=np.random.default_rng(4114)
 shape=342,2360
 x,y=coords(shape);x-=138.;y+=545.
 rough=field(shape,33,8,rng);pulp=field(shape,13,3,rng);drag=field(shape,137,4,rng)
 grain=field(shape,1,1,rng)
 # Cold reflected light in the gaps, under the individual stone cut-outs.
 ridge=np.interp(x,[0,275,503,708,982,1121,1490,1680,1920],[696,686,683,704,695,699,714,733,751])
 level=53.+7.6*rough+3.1*pulp+4.8*drag+grain*1.9
 tint=level+5.6
 a=ramp((y-ridge+10.*rough+2.*pulp)/14.)
 move(st,'ScreeShade',rgba(np.dstack([tint,level,level-2.]),a),6.8,-138,545,-1.265)
 # A narrow rim of snow peers over the foreground ink wash. Restrict
 # the chipped highlight to pixels along that edge, not the stones above.
 rim=np.interp(x,[0,400,561,669,746,825,902,1050,1210,1318,1420,1630,1810,1920],
 [686,709,728,732,725,736,748,755,765,770,778,790,794,803])
 y0=y-rim
 rim+=1.55*pulp+1.9*rough
 s=c.remap(f[1124],np.clip(x,0,1919),np.clip(y,0,815),c.INTER_LINEAR)
 rim_alpha=ramp((y-rim+16.)/12.)*ramp((rim-y+27.)/14.)*ramp((x-632.)/139.)*ramp((1928-x)/26.)
 move(st,'ThinSnowLip',rgba(s,rim_alpha)[138:292],12.1,-138,683,-1.59)
 # Dark foreground. Keep a muted red streak through the blue-black
 # ink and a rough, uneven white lip along the upper edge.
 blood=np.exp(-((x-1542.)/484.)**2)*np.exp(-((y0-16.+6.*rough)/25.)**2)
 shadow=ramp((y0-18.+7.*rough)/36.)*ramp((x-395.)/629.)
 falling=ramp((y0-36.)/48.)
 streak=1.4*drag+.57*pulp+1.41*field(shape,175,24,rng)+.41*grain
 b=28.6-14.8*shadow-7.5*falling-6.*blood+streak
 g=17.6-7.9*shadow-3.5*blood+streak*.86
 r=13.3-6.3*shadow+8.6*blood+streak*.84
 b+=6*ramp((629.-x)/605.)
 g+=4*ramp((629.-x)/605.)
 a=ramp((y-rim+1.7)/3.7)
 move(st,'MidnightInk',rgba(np.dstack([b,g,r]),a)[82:],13.,-138,627,-1.72)
 # The near snow mound moves faster than the hood-like dark rock behind it.
 cut(st,f,'NearDarkRock',15.,[(454,657),(464,621),(494,591),(517,567),(541,553),(558,553),(578,564),(589,586),(583,624),(572,655),(571,715),(566,747),(462,738)],-3.02,ref=1136,edge=1.31)
 cut(st,f,'WestRubble',14.8,[(0,671),(31,679),(47,652),(74,638),(95,646),(117,664),(148,686),(167,715),(0,719)],-3.4,ref=1136,edge=1.56)
 cut(st,f,'NearSnowBank',16.,[(39,687),(104,677),(151,631),(193,610),(235,602),(267,593),(297,593),(366,600),(428,604),(474,619),(505,660),(537,721),(586,758),(502,785),(379,776),(295,761),(229,765),(169,744),(118,742),(97,718),(34,706)],-3.83,ref=1136,edge=1.43)

def build():
 st=Stack(D,FIRST,LAST)
 pics=dict(source([1124,1136,1164]))
 floor(st,pics);materials(st,pics)
 st.dump('markers.json')
 scene=Scene([D/'background.json',D/'markers.json'])
 save(R/'markers.jpg',np.vstack([u8(scene.render(n)[393:].astype('float32')*2.2) for n in [1124,1164,1210]]))
if __name__=='__main__':build()
