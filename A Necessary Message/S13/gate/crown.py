"""Fit the approach of the traveller using the two curled locks and crown.
The wall and the bright letters are forbidden as tracking anchors."""
from .lamps import *
# x and apex of the silhouette, scale relative to 4855
GUIDE=np.array([(4811,935,486,.894),(4817,936,478,.91),(4822,938,458,.923),
 (4829,937,441,.94),(4838,941,420,.96),(4846,942,367,.978),(4855,942,324,1.),
 (4858,943,304,1.013),(4861,944,285,1.025),(4866,946,219,1.041),(4871,949,184,1.077),
 (4875,950,127,1.09),(4878,950,52,1.108),(4881,952,-37,1.123),(4883,953,-87,1.134)])
def start(n):return curve(GUIDE[:,0],GUIDE[:,1:],axis=0)(n)
W,H=624,860
TOP=22;MID=W//2
def sample(q,p,w=W,h=H,how=c.INTER_LINEAR):
 x,y,s=p
 M=np.float32([[s,0,x-MID*s],[0,s,y-TOP*s]])
 return c.warpAffine(q,M,(w,h),flags=how|c.WARP_INVERSE_MAP,borderMode=c.BORDER_CONSTANT)
def under(n):
 q=frame(n)
 v=c.addWeighted(q[:,:,1],.68,q[:,:,2],.32,0)
 v=c.GaussianBlur(v,(5,5),.89)
 # Normalised edges preserve the contour in the presence of the travelling veil.
 sm=c.resize(v,(480,204),interpolation=c.INTER_AREA)
 base=c.resize(c.GaussianBlur(sm,(0,0),1.75),(1920,816),interpolation=c.INTER_CUBIC)
 lightness=v.astype('float32')-base
 w=c.dilate(paper(n),np.ones((9,9),'uint8'))
 active=(1.-w.astype('float32'))
 active[:9]=0;active[-10:]=0
 band=unit((abs(lightness)-.4)/6.)
 return np.clip(lightness,-21.,21.)*band,active
def compare(n,t,ref):
 gain=t[2]
 fld,good=under(n)
 def score(x,y,s):
  dx=10
  # Match a small family of head sizes at the estimated growing distance.
  q=sample(fld,(x,y,s),W,276)
  g=sample(good,(x,y,s),W,276)
  weight=g[0:240,151:480]
  peak=q[0:240,151:480]
  m=ref[17:171,201:430].copy()
  p=c.matchTemplate(peak,m,c.TM_CCORR)
  a=c.matchTemplate(weight,m*m,c.TM_CCORR)
  b=c.matchTemplate(peak*peak*weight,(np.abs(m)>.6).astype('float32'),c.TM_CCORR)
  z=c.matchTemplate(peak*weight,m,c.TM_CCORR)/np.sqrt(np.maximum(1.,a)*np.maximum(4.,b))
  yy,xx=np.indices(z.shape,'float32')
  penalty=((xx-50.)**2+(yy-38.)**2)*.000082
  f=z-penalty
  _,v,_,(i,j)=c.minMaxLoc(f)
  return (v,(i-50),j-17)
 # Symmetrical search region to either side of the blocked position.
 fit=[]
 for size in np.arange(-4,5):
  s=gain+size*.017
  x,y=t[:2];y-=21.*s
  val,dx,dy=score(x,y,s)
  fit.append((val-.0031*size**2,x+dx*s,y+dy*s,s))
 return np.array(max(fit))
def fit_crown():
 ref=sample(under(PEAK)[0],start(PEAK))
 a=[]
 for n in range(4811,4884):
  t=start(n)
  a.append([n,*t,*compare(n,t,ref)])
  if n%10==0:print(n,flush=True)
 np.savetxt(S/'crown.csv',np.array(a),delimiter=',',fmt='%.5f',header='n,x,y,s,score,cx,cy,cs')
def check():
 a=np.loadtxt(S/'crown.csv',delimiter=',')
 out=[]
 for n in range(4812,4884,2):
  fit=a[n-4811,5:]
  cap=sample(frame(n),fit)
  im=u8(cap[:243,153:471].astype('float32')*2.8)
  for x in [116,159,200]:c.line(im,(x,0),(x,239),(87,60,192),1)
  for y in [22,72,134]:c.line(im,(0,y),(316,y),(87,60,192),1)
  c.putText(im,str(n),(4,51),0,.64,(28,94,240),1,c.LINE_AA)
  out.append(im)
 save(S/'heads.jpg',np.vstack([np.hstack(out[i:i+6]) for i in range(0,len(out),6)]))
if __name__=='__main__':fit_crown();check()
