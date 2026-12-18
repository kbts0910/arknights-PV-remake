"""Register independent title objects and derive timing cues. All artwork is drawn once."""
from .paint import *
letters={
'Start':(870,138,173,193,189,838,977),
'Verse':(944,138,258,270,275,831,999),
'Spirits':(944,143,309,363,376,845,1006),
'Broken':(944,425,310,695,376,873,1006),
'Signs':(944,545,398,684,437,873,1006),
'Strength':(944,138,575,477,640,906,1006),
'Undone':(967,673,543,1001,615,937,1006),
'Shadows':(1000,183,235,519,302,990,1049),
'Cast':(1037,166,323,335,387,1005,1050),
'While':(1037,450,323,649,389,1005,1050),
'Echo':(1037,716,322,1200,568,1015,1060),
'The':(1083,1012,474,1125,540,1041,1111),
'Fight':(1083,1152,473,1364,539,1041,1111),
'Rages':(1083,1429,473,1643,539,1047,1111),
'On':(1083,1679,473,1789,539,1066,1111),
'TopEye':(1083,1372,357,1479,464,1044,1111),
'LowEye':(1083,1110,492,1221,599,1044,1111),
'Side1':(1002,1719,72,1812,99,811,1111),
'Side2':(1002,1696,159,1812,187,910,1111),
}
def loc(k,n):
 n0,x,y,r,t,_,_=letters[k]
 t0=step(n)-step(n0)
 if k.startswith("Side"):return x,y
 return int(x),int(y-t0*2.15)
def detail(im):
 a=c.cvtColor(im,c.COLOR_BGR2GRAY).astype(np.float32)
 return a-c.GaussianBlur(a,(0,0),3.2)
def solve(k):
 n0,x,y,r,t,lo,hi=letters[k]
 ref=detail(scan()[n0-740,y-9:t+9,x-9:r+9])[9:-9,9:-9]
 if k in ('TopEye','LowEye'):
  ref[:,:22]=0;ref[:,-22:]=0
  if k=='LowEye':ref[:52]=0
 w,h=ref.shape[1],ref.shape[0]
 rows=[]
 for n in range(lo,hi+1):
  u,v=loc(k,n)
  a,b=max(0,u-118),max(0,v-180)
  scan_area=detail(scan()[n-740,b:min(816,v+h+180),a:min(1920,u+w+118)])
  if scan_area.shape[0]<h:continue
  score=c.matchTemplate(scan_area,ref,c.TM_CCOEFF_NORMED)
  _,q,_,(xx,yy)=c.minMaxLoc(score)
  pix=scan_area[yy:yy+h,xx:xx+w]
  coeff=(pix*ref).sum()/(ref*ref).sum()
  def offset(a,b,d):return float(np.clip(.5*(a-d)/(a-2*b+d+1e-6),-.5,.5))
  dx=offset(*score[yy,xx-1:xx+2]) if 0<xx<score.shape[1]-1 else 0
  dy=offset(*score[yy-1:yy+2,xx]) if 0<yy<score.shape[0]-1 else 0
  rows.append([n,x*0+a+xx+dx,b+yy+dy,q,float(coeff)])
 return np.array(rows)
def track():
 items={}
 for k in letters:
  l=solve(k)
  items[k]=l
  print(k,[(int(n),round(x,1),round(y,1),int(q*100),int(e*100)) for (n,x,y,q,e) in l.tolist() if (not n%7 and q>.18) or n==letters[k][0]],flush=True)
 np.savez(R/'letters.npz',**items)
if __name__=='__main__':track()
