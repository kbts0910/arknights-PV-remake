"""The out-of-focus foreground fence. Four iron loops, two strands apiece.
Project the curved centre line, barb knots and return wires at their own rate.
The measured shadow only softens the edges within the projected contour.
"""
from stage import *
from Studio.layers import draw,textures
# Extra holds are present only on the foreground exposure sheet.
STOPS=sorted(set(HOLDS)|{1125,1135,1146,1158,1168,1180,1191,1203,1213})
def t(n):return n-sum(k<=n for k in STOPS)
# Projected coordinates in pixels. Entries are left foot, near twist, post,
# far twist, right foot and crown height. The twists pass one another.
RAILS=[
 [(1109,1270,1310,1380,1450,1510,577),(1117,572,701,785,846,911,582),
  (1120,261,384,499,529,520,599),(1123,73,165,233,327,366,602),
  (1127,-260,-114,40,180,212,604),(1132,-680,-533,-318,-127,-76,617)],
 [(1128,1988,2155,2456,2605,2914,643),(1131,1751,1941,2220,2448,2718,634),
  (1134,1603,1810,2108,2316,2603,629),(1139,1444,1584,1887,2040,2321,619),
  (1143,1264,1360,1577,1710,2005,593),(1147,1105,1205,1349,1453,1670,589),
  (1151,985,1030,1123,1231,1358,587),(1155,808,839,816,922,947,592),
  (1157,696,756,662,748,703,594),(1159,656,722,587,661,541,596),
  (1163,485,471,282,347,162,609),(1167,333,256,-18,18,-206,611),
  (1171,200,105,-258,-274,-455,614),(1177,-27,-162,-603,-665,-794,619)],
 [(1157,2010,2062,2343,2658,3022,563),(1162,1761,1855,2157,2479,2792,561),
  (1167,1600,1672,1981,2329,2579,558),(1171,1510,1570,1811,2118,2380,555),
  (1177,1357,1390,1578,1888,2065,548),(1182,1224,1251,1388,1640,1759,546),
  (1187,1064,1077,1157,1318,1342,547),(1190,981,983,997,1161,1120,545),
  (1192,948,938,963,1092,1051,544),(1196,829,804,804,873,805,543),
  (1202,661,606,531,538,401,538),(1207,529,491,326,367,143,532),
  (1212,375,323,79,83,-182,527),(1216,277,192,-73,-136,-415,522),
  (1220,158,35,-263,-394,-671,522)],
 [(1189,2043,2125,2553,2898,2930,567),(1195,1835,1874,2300,2671,2748,561),
  (1200,1731,1765,2108,2390,2441,557),(1205,1615,1642,1967,2197,2283,553),
  (1210,1483,1513,1842,2002,2072,549),(1215,1355,1395,1666,1850,1880,548),
  (1220,1228,1267,1439,1568,1612,548)]]
def projected(rail,n):
 a=np.array(RAILS[rail])
 times=[t(k) for k in a[:,0]]
 return np.array([np.interp(t(n),times,col) for col in a[:,1:].T])

def curve(coords):
 a=np.asarray(coords,dtype='float32')
 v=np.vstack([a[0]*2-a[1],a,a[-1]*2-a[-2]])
 ts=np.arange(0,1,.055,dtype='float32')[:,None]
 return np.vstack([p+.5*ts*((s-u)+ts*((2*u-5*p+4*s-d)+ts*(-u+3*p-3*s+d))) for u,p,s,d in zip(v,v[1:],v[2:],v[3:])]+[a[-1:]])

def sketch(rail,n,top=371):
 L,B,P,Q,H,py=projected(rail,n)
 x0=max(0,int(min(L,B,P,Q,H))-178)
 x1=min(1920,int(max(L,B,P,Q,H))+191)
 if x1-x0<5:return
 w=x1-x0
 canvas=np.zeros((816-top,w),'uint8')
 def line(points,th=17,amount=255,bend=True):
  p=curve(points) if bend else np.array(points)
  c.polylines(canvas,[np.int32(np.round(p-[x0,top]))],False,amount,int(th),c.LINE_AA)
 def knot(x,y,rx,ry,angle=0):
  c.ellipse(canvas,(int(x-x0),int(y-top)),(rx,ry),angle,0,360,255,-1,c.LINE_AA)
 if rail==0:
  line([(L,850),(B,754),(P,689),(P+4,594),(P+9,554)],33)
  line([(B-120,711),(P,710),(Q,727),(H,835)],27)
  line([(P-80,791),(Q,769),(Q+48,812)],32)
  knot(P,668,23,47,12)
 elif rail==1:
  k=(P-B)
  path=[(L,850),(L+(B-L)*.37,755),(B,688),(B+k*.35,650),(B+k*.68,638),(P,py),(P+(Q-P)*.72,py+18),(Q,677),(Q+(H-Q)*.7,736),(H,858)]
  line(path,19)
  line([(x+14*np.sin(i*1.91),y+13*np.cos(i*1.24)) for i,(x,y) in enumerate(path)],11)
  # Working barb and binding.
  knot(B,692,28,24,-22)
  line([(B+16,741),(B+4,683),(B+k*.18,654),(B+k*.18+19,576)],14)
  line([(B,663),(B+77,704),(B+116,699)],13)
  knot(P,py,26,22,-5)
  line([(P+7,py+37),(P,py-24),(P-15,py-130)],22)
  line([(P-100,py-6),(P-7,py),(P+43,py+19)],19)
  line([(P-20,py-32),(P+14,py),(P+60,py+89)],15)
  knot(Q,677,42,24,17)
  line([(Q-58,733),(Q-21,682),(Q+47,676),(Q+137,638)],25)
  line([(Q-26,735),(Q+14,689),(Q+27,618)],15)
 elif rail==2:
  d=P-B
  z=1 if d>0 else -1
  a=B+.14*d
  apex=P+.18*(Q-P)
  path=[(L,861),(L+(B-L)*.43,763),(B,692),(a,630),(a+.17*d,601),(a+.47*d,598),(P,py),(apex,py-32),(apex+(Q-apex)*.48,py+12),(Q,686),(H,856)]
  line(path,16)
  line([(x+7*np.sin(i*1.7),y+8*np.cos(i*1.41)) for i,(x,y) in enumerate(path)],9)
  knot(B,691,18,29,18)
  line([(B-12,731),(B+8,695),(B+90,716)],14)
  line([(a-52,586),(a,636),(B+2,704)],12)
  knot(P,py,32,21,-26)
  line([(P-47,py+68),(P-2,py),(P+33,py-35),(P+91,py-66)],14)
  line([(P-39,py-94),(P+11,py-43),(P+28,py-11)],20)
  line([(P-9,py+22),(P+34,py+43),(P+69,py+86)],15)
  knot(Q,689,29,49,-32)
  line([(Q-48,708),(Q,697),(Q+78,691),(Q+170,644)],17)
  line([(Q-48,717),(Q,681),(Q+30,635)],22)
 else:
  d=P-B
  a=B+.295*d
  path=[(L,851),(B,740),(a-25,641),(a,616),(a+.32*d,587),(P-80,py-9),(P,py),(Q-22,679),(Q,719),(H,845)]
  line(path,17)
  line([(x+9*np.sin(i*1.45),y+12*np.cos(i*1.01)) for i,(x,y) in enumerate(path)],12)
  knot(B,748,17,28)
  line([(B-43,737),(B+29,741),(B+95,748)],11)
  knot(a,616,26,16,-28)
  line([(a-6,678),(a+8,621),(a+31,576),(a+58,537)],13)
  line([(a,607),(a+33,583),(a+109,589)],11)
  knot(P,py,33,20)
  line([(P-34,py+129),(P-29,py+32),(P+12,py),(P+94,py-17),(P+106,py-60)],17)
  line([(P-54,py-13),(P+36,py+21),(P+91,py+6)],24)
  knot(Q,714,30,36)
 return x0,canvas
def soften(a,sigma):
 h,w=a.shape
 z=c.resize(a,(max(1,w//3),h//3),interpolation=c.INTER_AREA)
 return c.resize(c.GaussianBlur(z,(0,0),sigma/3),(w,h),interpolation=c.INTER_CUBIC)
def relief(raw,wire,bg,letter,rail,n):
 canvas=wire.astype('float32')/255.
 blur=[11.,8.15,5.45,5.7][rail]
 if rail==1 and n>1142:blur=min(10.6,blur+.12*(n-1142))
 if n>1216:blur+=max(0,n-1216)*.38
 prior=unit(soften(canvas,blur))
 # Fit shadow pressure at the pen line. Outside this envelope the wire
 # always remains transparent. Cover areas reserved for the moving type.
 limit=unit(soften(canvas,28.)*5.5)
 v=c.GaussianBlur(raw[:,:,1].astype('float32'),(9,9),2.15)
 ambient=c.GaussianBlur(bg[:,:,1].astype('float32'),(15,15),3.9)
 dense=unit((ambient-v-2.6)/np.maximum(ambient-7.,12.))
 dense*=ramp((ambient-v-5.)/8.)
 dense*=ramp((52.-v)/23.)
 score=unit((ambient-13.)/14.)
 score*=1.-unit(soften(1.-letter[:,:,0].astype('float32')/255.,4.6)*4.6)
 # Retain the hand projection on nearly black snow or behind the typography.
 score*=.88 if n>=1190 else .914
 if rail==0:score*=.57
 score=c.GaussianBlur(score,(11,11),2.)
 ink=(prior*.986)*(1.-score)+soften(dense,2.65)*score*limit
 ink=unit(ink*1.015)
 ink[ink<.028]=0
 return rgba((12.,5.,5.),ink)
def make():
 top=371
 st=Stack(D,FIRST,LAST)
 bg=Scene([D/f for f in ['background.json','markers.json','banner.json']],origin=top+132,h=816-top)
 txt=Scene([D/f for f in ['verse.json','ground.json']],origin=top+132,h=816-top,bg=255)
 plates={}
 def alpha(dst,obj,p,n):
  fn=obj['file']
  if fn not in plates:
   image=textures.get(fn).copy()
   image[:,:,:3]=0
   plates[fn]=image
  draw(dst,plates[fn],p,origin=132+top)
  return True
 checks={}
 ids=[1117,1123,1135,1141,1145,1151,1156,1160,1166,1173,1177,1183,1188,1194,1200,1205,1211,1216]
 for n,fr in source(range(1109,1222)):
  if n in STOPS:continue
  last=n
  while last+1 in STOPS:last+=1
  active=[i for i,tbl in enumerate(RAILS) if tbl[0][0]<=n<=tbl[-1][0]]
  if not active:continue
  base=bg.render(n)
  mask=txt.render(n,custom=alpha)
  check=base.copy() if n in ids else None
  for rail in active:
   pair=sketch(rail,n,top)
   if pair is None:continue
   x,p=pair
   r=np.s_[:,x:x+p.shape[1]]
   if n>=1119:
    img=relief(fr[top:][r],p,base[r],mask[r],rail,n)
   else:img=rgba((12.,5.,5.),unit(soften(p.astype('float32')/255.,12.)))
   y,xs=np.where(img[:,:,3]>3)
   if not y.size:continue
   top0=max(0,y.min()-3);x0=max(0,xs.min()-4);x1=min(img.shape[1],xs.max()+5)
   cut=img[top0:,x0:x1].copy()
   st.still(f'Foreground{rail}_{n}',cut,63.+rail,n,last,x+x0,top+top0)
   if check is not None:draw(check,img,[x,top-124,1.,1.,0.],origin=132+top)
  if check is not None:
   for obj,pose in txt.byframe[n]:
    draw(check,textures.get(obj['file']),pose,origin=132+top)
   pair=np.hstack([fr[top:],check])
   tile=fit(u8(pair.astype('float32')*2.),.357)
   c.putText(tile,str(n),(6,24),0,.6,(65,235,237),1,c.LINE_AA)
   checks[n]=tile
  if n%20==0:print('Wire',n,len(st.layers),flush=True)
 st.dump('wire.json')
 ims=list(checks.values())
 for i in range(0,len(ims),6):save(R/f'wire_compare{i}.jpg',np.vstack(ims[i:i+6]))
 print('Foreground wire drawings',len(st.layers))
if __name__=='__main__':make()
