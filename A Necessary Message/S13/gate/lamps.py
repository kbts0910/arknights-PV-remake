"""Refine optical tracks on the red pairs of lamps and the silhouette.
A projection is stored relative to the F4855 battlements."""
from .track import *
from scipy.optimize import least_squares
BULBS=np.array([(218,565),(442,634),(472,634),(666,633),(696,632),(1117,630),(1146,630),(1373,628),(1697,549),(1656,546),(706,465),(194,805),(682,776)],float)
C=np.array([960.,408.])
def mat(p):
 dx,dy,s,angle=p
 co=1.+s*.001;sn=angle*.001
 linear=np.array([[co,sn],[-sn,co]],float)
 return np.column_stack([linear,C-linear@C+[dx,dy]])
def seed(n):
 p=motion()[n-4811]
 if n>=4878:
  x,y,z,r=motion()[4877-4811][9:13]
  # Edge tracking takes over once the rectangular occluder swallows the lamps.
  v=(n-4877)
  y+={4878:-17.,4879:-35.,4880:-55.,4881:-81.,4882:-114.,4883:-114.}[n]
  return np.array([x,y,z-v*.28,r])
 return p[9:13]
@lru_cache(1)
def motion():return np.loadtxt(S/'rail.csv',delimiter=',')
def lights(n,init):
 q=frame(n)
 # The lamp cores are much redder than the incandescent veil.
 red=q[:,:,2].astype('float32')
 high=red-c.GaussianBlur(red,(0,0),5.1)
 sal=high*ease(red-q[:,:,1].astype('float32'),5.,41.)
 sal*=1.-ease(q[:,:,1].astype('float32'),132.,180.)
 if n<4832 or 4858<=n<=4860:sal[:488]=0.
 if n>=4861:
  black=c.dilate(paper(n),np.ones((11,11),'uint8'))
  sal[black>0]=0.
 y,x=np.indices((43,43),'float32')
 a=[]
 for j,(px,py) in enumerate(BULBS):
  tx,ty=mat(init)@np.array([px,py,1.])
  if ty>837.:continue
  s=c.getRectSubPix(sal,(43,43),(float(tx),float(ty)))
  peak=np.max(s)
  if peak<12.:continue
  bias=np.exp(-((x-21.)**2+(y-21.)**2)/320.)
  pos=np.argmax(s*bias)
  v,u=divmod(int(pos),43)
  if s[v,u]<15 or min(u,v)<2 or max(u,v)>40:continue
  # Avoid combining lamps, even when the two bright cores look like a dash.
  area=unit((s/s[v,u]-.23)/.77)*np.exp(-((x-u)**2+(y-v)**2)/17.)
  sx=np.sum(area*x)/max(.001,area.sum());sy=np.sum(area*y)/max(.001,area.sum())
  a.append([j,px,py,sx-21.+tx,sy-21.+ty,min(1.,peak/95.)])
 return a
def refine(n):
 base=seed(n)
 data=np.array(lights(n,base))
 if len(data)<2:return base,len(data)
 def error(state):
  M=mat(state)
  calc=data[:,1:3]@M[:,:2].T+M[:,2]
  d=(calc-data[:,3:5])*data[:,5:6]
  prior=(state-base)*np.array([.46,.53,.3,.83])
  return np.r_[d.ravel(),prior]
 fit=least_squares(error,base,loss='cauchy',f_scale=1.89).x
 return fit,len(data)
def record():
 M=[];T=[]
 for n in range(4811,4884):
  pose,rate=refine(n)
  if n>4878:pose=seed(n)
  d=seed(n)
  M.append(pose);T.append([n,rate,*d,*pose])
 np.savetxt(S/'lampfit.csv',np.array(T),delimiter=',',fmt='%.5f')
 states=np.stack(M)
 # Interpolate through the lowest contrast interval near the black.
 y=np.arange(4811,4884)
 for col in range(4):
  blur=gaussian_filter1d(states[:,col],[2.,.84,1.22,2.55][col],mode='nearest')
  tol=[.21,.63,.45,.03][col]
  if col==1:blur[y>4873]=states[y>4873,col]
  states[:,col]=tol*states[:,col]+(1.-tol)*blur
 states-=states[PEAK-4811]
 captures=json.dumps({str(n):mat(states[n-4811]).round(7).tolist() for n in y},indent=1)
 (D/'wall.json').write_text(captures,encoding='utf8')
@lru_cache(1)
def transforms():return json.loads((D/'wall.json').read_text())
def wall(n):return np.float32(transforms()[str(n)])
def local(x,n,w=2000,h=1000,start=(-40,-40),interpolation=c.INTER_LINEAR):
 M=wall(n)
 M[:,2]+=M[:,:2]@np.array(start)
 return c.warpAffine(x,M,(w,h),flags=interpolation|c.WARP_INVERSE_MAP,borderMode=c.BORDER_CONSTANT)
def expose(x,n,w=1920,h=816,start=(-40,-40),interpolation=c.INTER_LINEAR):
 M=wall(n)
 M[:,2]+=M[:,:2]@np.array(start)
 return c.warpAffine(x,M,(w,h),flags=interpolation,borderMode=c.BORDER_CONSTANT)
def verify():
 tiles=[]
 for n in [4812,4821,4830,4839,4845,4855,4863,4871,4874,4876,4878,4880]:
  q=frame(n)
  a=local(q,n)
  r=u8(a.astype('float32')*3.15)
  for px,py in BULBS:
   c.circle(r,(int(px)+40,int(py)+40),8,(44,242,231),1,c.LINE_AA)
  r=np.hstack([r[340:765,:750],r[340:765,1300:]])
  r=fit(r,.44)
  c.putText(r,str(n),(8,158),0,.58,(56,77,255),1,c.LINE_AA)
  tiles.append(r)
 save(S/'alignment.jpg',np.vstack([np.hstack(tiles[k:k+2]) for k in range(0,len(tiles),2)]))
if __name__=='__main__':
 record();verify()
