"""Working projections of the six closest ravens and the small trailing flock."""
from .sightings import *
from scipy.ndimage import label as sign
# Hand blocked in screen coordinates at the cycle extremes.
GUIDES={
 'Lead':[(3712,104,81,1.10),(3735,130,293,1.04),(3756,180,445,1.02),(3775,213,462,1.09),
  (3788,259,467,1.067),(3802,317,431,1.03),(3819,399,373,1.036),(3831,449,355,1.015),
  (3839,480,335,1),(3848,516,305,.98),(3859,557,273,.957),(3873,606,235,.933),(3890,665,208,.887),(3911,727,185,.86)],
 'North':[(3732,0,357,.87),(3755,79,346,.836),(3777,129,312,.824),(3798,196,274,.806),
  (3817,248,248,.794),(3839,318,205,.778),(3858,371,181,.773),(3873,415,151,.75),(3892,457,132,.71),(3911,505,117,.70)],
 'South':[(3770,116,814,.86),(3796,190,741,.845),(3814,243,715,.82),(3839,315,673,.8),
  (3858,369,618,.784),(3873,412,590,.76),(3892,455,558,.73),(3911,510,530,.704)],
 'East':[(3712,1428,826,.69),(3726,1433,594,.66),(3748,1444,420,.65),(3778,1448,260,.635),
  (3802,1469,225,.621),(3819,1485,210,.60),(3839,1500,172,.586),(3858,1519,154,.57),
  (3873,1532,132,.55),(3892,1545,119,.534),(3911,1561,115,.51)],
 'Near':[(3815,1588,953,1.22),(3857,1436,852,1.20),(3877,1384,807,1.15),(3892,1344,783,1.1),(3911,1283,747,1.10)],
 'Edge':[(3812,2024,726,1.11),(3840,1935,714,1.08),(3857,1899,680,1.03),(3873,1870,616,.99),(3911,1832,522,.94)]}
def guide(name,n):
 table=np.array(GUIDES[name])
 t=float(np.clip(n,table[0,0],table[-1,0]))
 return PchipInterpolator(table[:,0],table[:,1:],axis=0)(t)
def local(img,cx,cy,scale,w=284,h=308):
 M=np.float32([[scale,0.,cx-.5*scale*w],[0.,scale,cy-.5*scale*h]])
 return c.warpAffine(img,M,(w,h),flags=c.WARP_INVERSE_MAP|c.INTER_LINEAR,borderMode=c.BORDER_CONSTANT)
def fish(n,name):
 im=local(frame(n),*guide(name,n))
 y,x=np.indices(im.shape[:2],np.float32)
 cv=c.cvtColor(im,c.COLOR_BGR2GRAY).astype('float32')
 b=c.resize(cv,(71,77),interpolation=c.INTER_AREA)
 flat=c.morphologyEx(b,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(39,39)))
 d=c.resize(flat,im.shape[1::-1],interpolation=c.INTER_CUBIC)-cv
 level=knots(n,[(3712,13),(3766,17),(3810,25),(3849,42),(3899,46)])
 if name=='North':level*=.64
 if name=='East':level*=.82
 return d/level
def make_grid(ids,name,file):
 pairs=[]
 for n in ids:
  q=fish(n,name)
  r=u8(q*157)
  a=c.cvtColor(r,c.COLOR_GRAY2BGR)
  for x in [62,142,222]:c.line(a,(x,0),(x,307),(92,78,41),1)
  for y in [34,154,274]:c.line(a,(0,y),(283,y),(92,78,41),1)
  c.putText(a,str(n),(6,24),0,.57,(81,165,249),1,c.LINE_AA)
  pairs.append(a)
 h=np.vstack([np.hstack(pairs[i:i+5]) for i in range(0,len(pairs),5)])
 save(Q/(file+'.jpg'),h)
def body():
 for name in GUIDES:
  box=GUIDES[name]
  seq=np.linspace(max(box[0][0],3724),min(3905,box[-1][0]),20).astype(int)
  make_grid(seq,name,'field_'+name)
if __name__=='__main__':body()
