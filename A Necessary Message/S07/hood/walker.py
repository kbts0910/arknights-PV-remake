"""Far silhouette with separated hair, wind-borne ribbon, cape, shoes and standards."""
from plains import *
A=D/'distant'

class Drawing:
 def __init__(self,st,n,source,bg,x,y,w,h,motion):
  self.st=st;self.n=n;self.x=x;self.y=y;self.motion=motion
  self.s=source[y:y+h,x:x+w].copy()
  self.b=bg[y:y+h,x:x+w].copy()
  self.sz=h,w
  self.delta=np.max(c.absdiff(self.b,self.s),axis=2).astype('float32')
  self.sigma=SIGMA.get(n,.2)
  self.dx=shift(motion,n)
  self.X=np.arange(x,x+w,dtype='float32')[None]-self.dx
  self.Y=np.arange(y,y+h,dtype='float32')[:,None]
  self.img=None
 def region(self,pts,soft=.8):
  return poly(pts,soft,self.sz,(self.x-self.dx,self.y))
 def begin(self,a):
  self.img=cut(unit(a),self.s,self.b)
 def take(self,name,z,mask=None):
  if mask is None:mask=1.
  remain=self.img[:,:,3]
  out=u8(remain*mask)
  if not np.any(out>6):return
  p=self.img.copy()
  p[:,:,3]=out
  remain[:]=u8((remain.astype('float32')-out)*255./np.maximum(1.,255.-out))
  l,t,r,b=bbox(out,1)
  p=p[t:b,l:r]
  p[p[:,:,3]==0,:3]=0
  # No red or orange ribbon is sampled into the far field. Let the camera
  # move a final fraction of a pixel under the incoming foreground wipe.
  stop=LAST if self.n==CORD-1 else self.n+int(self.n+1 in HOLDS)
  keys=[[q,self.x+l+shift(self.motion,q)-self.dx,self.y+t+132,1.,1.,0.] for q in range(self.n,stop+1)]
  self.st.track(name+'_'+str(self.n),p,z,keys)

def ribbon(shape):
 # Thin line whipping behind the collar. On the final frames its free end
 # doubles back while the wave crest passes in front of the leftward cape.
 n=shape.n
 x=np.float32([62,80,99,118,136,154,173,191,208,224])
 y=tween({
  2599:[345,346,350,356,364,373,382,386,390,387],
  2608:[348,351,356,364,374,383,391,394,393,388],
  2613:[359,361,365,372,382,389,393,393,391,388],
  2619:[356,360,370,381,388,390,388,385,385,388],
  2625:[348,357,370,382,389,389,386,383,384,387],
  2633:[350,359,371,382,388,383,379,379,382,388],
  2642:[361,372,383,386,383,378,376,379,385,391],
  2650:[376,381,387,386,383,378,375,380,387,394],
  2659:[385,386,387,384,379,376,376,383,391,394],
  2669:[388,386,384,380,376,375,380,388,395,394],
  2679:[391,388,384,378,375,376,381,391,395,394],
  2682:[388,385,381,377,375,376,381,391,395,394]},n)
 yy=np.interp(shape.X,x,y).astype('float32')
 m=fade(abs(shape.Y-yy),16.,7.)*fade(shape.X,61.,78.)*fade(shape.X,222.,210.)
 g=shape.s[:,:,1]
 high=c.morphologyEx(g,c.MORPH_CLOSE,np.ones((17,9),'uint8'))
 stroke=c.subtract(high,g).astype('float32')
 ink=unit((stroke-2.5)/44.)*fade(stroke,2.5,9.)
 return m*ink

def traveller(st,n,source,bg):
 f=Drawing(st,n,source,bg,25,286,369,269,'foot')
 x,y=f.X,f.Y
 # A tight gate around the back silhouette and the lifted hem.
 outline=[218,351,233,342,253,339,264,349,263,369,273,383,273,404,306,456,
          285,475,269,463,264,481,268,501,232,503,229,473,179,482,192,459,
          150,438,153,410,164,397,203,389]
 broad=f.region(outline,max(1.7,f.sigma*.9))
 if f.sigma>1:
  broad=blur(c.dilate(broad,np.ones((int(f.sigma*2+2),)*2,'uint8')),max(1.,f.sigma*.6))
 d=f.delta
 g=f.s[:,:,1].astype('float32')
 strand=ribbon(f)
 head=f.region([241,349,248,343,260,345,264,352,261,365,268,380,242,388,237,371,236,360],1.2+f.sigma*.46)
 foot=f.region([236,452,258,452,260,476,259,491,264,498,248,498,246,493,244,497,237,497,235,486],1.1+f.sigma*.34)
 coat=f.region([247,369,263,378,265,405,292,451,276,445,260,436,247,447,
                229,446,201,440,180,448,160,435,164,423,201,414,215,403,214,390],2.+f.sigma*.7)
 if n<=2606:
  a=unit((d-3.4)/79.)*broad
  a=np.maximum(a,coat*fade(d,11.,49.))
  a=np.maximum(a,head*fade(d,9.,24.))
 else:
  # The dark hem is mostly opaque. White air remains visible between individual
  # points and below the high flap. Quiet blue cloth stays behind the head.
  pressure=unit((d-9.)/78.)*fade(d,10.,27.)
  ink=fade(g,179.,131.)
  lo=fade(y,411.,431.)
  solid=np.maximum(pressure*(1-.62*lo),ink)
  a=solid*broad
  a=np.maximum(a,coat*fade(d,10.,55.))
  a=np.maximum(a,head*fade(d,7.,17.))
  a=np.maximum(a,foot*fade(d,5.,25.))
 a=np.maximum(a,strand)
 if n>=2605:
  # A low briar straddles the heel. Keep the thin branches behind the
  # character, with their own registration rather than stuck to the boots.
  briar=f.region([261,466,276,467,291,463,314,448,340,445,332,495,311,507,266,500],1.35)
  frost=f.region([121,431,147,434,154,440,167,449,194,456,200,471,146,468,116,457],1.55)
  wing=fade(g,165.,94.)*fade(y,476.,446.)
  brush=unit((briar+frost)*(1.-wing))
  stroke=c.absdiff(g,blur(g,2.4))
  pressure=unit((d-2.2)/29.)*np.maximum(fade(stroke,1.5,6.),fade(d,16.,39.))
  a=np.maximum(a,pressure*brush)
 f.begin(a)
 if n>=2605:f.take('Briars',188,brush)
 flap_edge=np.interp(x,[125,155,174,191,206,217,238,250],[412,415,412,409,406,400,391,388])
 flap_edge=flap_edge+np.interp(n,[2599,2615,2632,2648,2676,2682],[0,0,1,2,2,1])
 # Keep the fine trailing line distinct from the much darker short pennon.
 f.take('Thread',205,fade(x,214,207)*fade(y,399.,393.)*fade(strand,.03,.23))
 f.take('HornTip',204,f.region([207,327,239,328,244,345,251,358,236,354,223,349],.78))
 f.take('Rim',203,f.region([231,355,252,349,273,344,274,363,257,382,234,380],.72))
 f.take('ShortPennon',200,fade(x,224,212)*fade(y-flap_edge,1.,-1.))
 f.take('TravellerHead',201,f.region([196,315,284,309,283,379,262,389,245,379,220,372],1.2))
 f.take('UpperCape',199,f.region([184,387,242,368,267,380,264,394,249,410,214,400],1.2))
 f.take('Shoes',198,f.region([236,458,266,453,270,473,279,514,213,516,231,482],.65))
 f.take('LongWing',197,f.region([126,412,223,386,250,400,226,418,207,430,200,453,176,468,127,469],.91))
 f.take('RaggedHem',196,fade(y,428.,435.)*fade(x,263.,250.))
 f.take('OuterSleeve',195,f.region([256,389,325,389,331,495,276,494,265,462,253,431],1.15))
 f.take('TravellerBody',194)

def banners(st,n,source,bg):
 f=Drawing(st,n,source,bg,902,210,324,405,'mast')
 x,y=f.X,f.Y
 s=f.sigma
 # Flag teeth, four spear points and the loose double cord between them.
 left=[976,441,988,380,990,332,1001,332,1006,367,1013,405,1028,437,1025,454,1013,434,1019,494,993,502,984,460]
 high=[1024,422,1033,385,1033,321,1044,248,1057,252,1078,361,1086,418,1074,460,1055,470,1047,513,1034,524,1035,452,1016,437]
 tilted=[1040,515,1050,488,1066,411,1095,265,1106,267,1115,392,1123,440,1098,457,1078,440,1067,491,1059,516]
 right=[1102,510,1124,400,1140,336,1152,339,1151,375,1160,446,1154,496,1123,503]
 masks=[]
 for pts in (left,high,tilted,right):
  m=f.region(pts,max(1.25,s*.74))
  if s>1:m=blur(c.dilate(m,np.ones((int(2*s+2),)*2,'uint8')),s*.6)
  masks.append(m)
 a,b,c1,d=masks
 broad=np.maximum.reduce(masks)
 cords=f.region([985,384,1013,375,1034,428,1061,364,1093,375,1104,404,
                 1080,456,1048,448,1007,448,994,419],1.8)
 reflections=np.maximum.reduce([f.region(pts,2.8) for pts in [
  [982,488,1008,488,1014,536,989,545,976,542,986,516],
  [1032,492,1059,492,1068,555,1033,562],
  [1102,491,1149,487,1161,553,1115,557,1096,533]]])
 # The highlights in the loose threads are brighter than the blue sky.
 # Sheer gap colours never travel with the flag masks.
 delta=f.delta
 eta=np.interp(n,[2599,2603,2607,2620],[3.,4.,3.7,2.6])
 k=unit((delta-eta)/23.)*fade(delta,eta,eta+4)
 if s<1.5:
  k=np.maximum(k,fade(delta,12.,29.))
  k*=fade(delta,eta-.4,eta+3)
  green=f.s[:,:,1].astype('float32')
  local=c.absdiff(green,blur(green,3.))
  ridge=fade(abs(y-377.),12.,2.)*fade(green,50,78)
  k*=1.-ridge*(1.-fade(local,1.6,12.))*(1.-fade(delta,13.,24.))
 density=np.maximum.reduce([broad,cords*fade(delta,5,13),reflections])
 f.begin(k*density)
 f.take('BannerEcho',224,reflections*fade(y,496,501))
 f.take('Wire',223,cords*fade(y,333.,407.)*fade(y,459.,445.)*(1.-np.maximum.reduce([a,b,c1,d])))
 # Each pointed shaft follows the measured camera plane. Dark cloth passes
 # over the pole, while the lower pennons move apart and back together.
 f.take('RightShaft',222,fade(abs(x-(1142.-.184*(y-348))),3.1,1.1)*d)
 f.take('RightOriflamme',221,d)
 f.take('TiltedShaft',220,fade(abs(x-(1102.-.211*(y-276))),2.8,1.3)*c1)
 f.take('TiltedFlag',219,c1)
 f.take('CrownShaft',218,fade(abs(x-(1050.-.03*(y-268))),3.7,1.6)*b)
 f.take('HighFlag',217,b)
 f.take('LeftShaft',216,fade(abs(x-(997.+.028*(y-341))),2.9,.9)*a)
 f.take('LeftFlag',215,a)
 f.take('Guys',214)

SAMPLE=[2599,2601,2603,2606,2609,2614,2625,2639,2652,2660,2675,2682]
def paint(test=False):
 st=stack(A,FAR,LAST)
 field=Scene([D/'plains/layers.json',D/'halo/layers.json'])
 ids=SAMPLE if test else [n for n in range(FAR,CORD) if hold(n)==n]
 for n,b in active(ids):
  f=field.render(n)
  traveller(st,n,b,f)
  banners(st,n,b,f)
  print(n,len(st.layers),flush=True)
 st.dump('test.json' if test else 'layers.json')

def check(test=True):
 lists=[D/'plains/layers.json',D/'halo/layers.json',A/('test.json' if test else 'layers.json')]
 full=Scene(lists)
 ls=json.loads(lists[2].read_text(encoding='utf8'))['layers']
 cel=Scene([{'layers':[z for z in ls if not z['name'].startswith('Briars_')]}],bg=79)
 people=[];poles=[]
 for n,b in active(SAMPLE):
  f=full.render(n)
  g=cel.render(n)
  d=c.absdiff(b,f)
  print(n,' '.join('%.3f'%m.mean() for m in (d,d[:294],d[303:516,55:336],d[252:570,961:1177],d[421:655,412:896],d[520:,:630])),flush=True)
  def group(samples,region,contrast=False):
   t=np.hstack([v[region] for v in samples])
   if contrast:t=u8((t.astype('float32')-31.)*1.68+41)
   c.putText(t,str(n),(7,17),0,.52,(39,111,191),1,c.LINE_AA)
   return t
  people.append(group([b,f,g],np.s_[310:522,38:362]))
  poles.append(group([b,f,g],np.s_[251:560,941:1170],True))
  if n in [2603,2609,2625,2682]:
   save(R/'pieces'/f'join{n}.jpg',f)
 for i in range(0,12,6):
  save(R/f'Travellers{i//6}.jpg',np.vstack(people[i:i+6]))
  save(R/f'Standards{i//6}.jpg',np.vstack(poles[i:i+6]))
if __name__=='__main__':
 paint('test' in sys.argv)
 check('test' in sys.argv)
