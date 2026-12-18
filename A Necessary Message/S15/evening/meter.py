"""Aperture, fade, subpixel camera drifts and local light samples."""
from palette import *
SCENERY=5377
DARK=5619
VIEWS=[5375,5376,5377,5379,5382,5385,5390,5400,5412,5424,5442,5458,5474,5495,5510,5520,5526,5550,5561,5574,5580,5590,5600,5611,5617,5619,5624]
SITES={'mountain':(384,396,772,628),'western':(134,508,690,725),'ridge':(749,527,1164,691),
 'sky':(969,319,1752,494),'east':(1518,528,1873,700),'grove':(237,674,825,774),
 'tree':(909,571,1075,800),'trunk':(914,676,1037,884),
 'swords':(158,776,883,872),'grave':(1167,804,1681,890),'sunglow':(1400,553,1584,687)}
def clip(box):
 x,y,r,b=box
 return np.s_[y:b,x:r]
def contrast(img):
 lum=c.cvtColor(img,c.COLOR_BGR2GRAY).astype('float32')
 return lum-c.GaussianBlur(lum,(0,0),3.)
def align(a,b,site,y0,y1):
 x,t,r,z=site
 d=11;t=max(t,y0+12);z=min(z,y1-12)
 if z-t<46:return np.nan,np.nan,np.nan
 u=a[t:z,x:r]
 v=b[t-d:z+d,x-d:r+d]
 f=c.matchTemplate(v,u,c.TM_CCORR_NORMED)
 _,value,_,(i,j)=c.minMaxLoc(f)
 def pos(row,k):
  if k<1 or k==len(row)-1:return k-d
  l,m,h=row[k-1:k+2]
  return k-d+(.5*(h-l)/max(1e-5,2*m-l-h))
 return pos(f[j],i),pos(f[:,i],j),value
def extract():
 rows=[];summary=[];motion=[];samples=[];solar=[];frameset=[]
 fixed=contrast(full(5495))
 clips={key:[] for key in ['fig','ribbon','sun','grove']}
 for n,src in frames(range(FIRST,LAST+1)):
  # The outside of the letterbox remains dark while the opening widens.
  v=src.mean(axis=(1,2));m=sk=src[:,:,2].mean(1)
  y=np.where(v>2.1)[0]
  if y.size:
   y0,y1=int(y[0]),int(y[-1]+1)
  else:y0,y1=132,948
  if n>=5590:y0,y1=132,948
  upper=y0+np.arange(-4,12);lower=y1-1-np.arange(-4,12)
  edge=[*np.round(v[upper],4),*np.round(v[lower],4)]
  lo,hi=c.minMaxLoc(src[:,:,2])[:2]
  row=[n,y0,y1,v[480:720].mean(),sk[476:723].mean(),lo,hi,*edge]
  rows.append(row)
  if n%5==0 or n in VIEWS:
   a=contrast(src)
   data=[]
   for tag,site in SITES.items():
    data.extend(align(fixed,a,site,y0,y1))
   motion.append([n,*data])
  levels=[]
  for region in [(39,306,249,459),(510,342,738,410),(350,569,692,679),
      (643,500,935,602),(897,329,1065,483),(972,632,1098,711),
      (1186,370,1517,485),(1290,593,1359,664),(1460,626,1525,676),
      (1614,550,1821,691),(1759,401,1918,527),(185,720,483,778),
      (923,821,989,866),(1402,786,1699,867)]:
   levels.extend(src[clip(region)].mean((0,1)))
  samples.append([n,*levels])
  if n in VIEWS:
   print(n,y0,y1,np.round(row[3:7],1),'top',np.round(row[10:15],2),'low',np.round(row[26:31],2),flush=True)
   for key,region in [('fig',(889,541,1172,949)),('ribbon',(919,754,1205,892)),('sun',(1300,502,1735,713)),('grove',(259,660,719,769))]:
    part=src[clip(region)].copy()
    c.putText(part,str(n),(4,16),0,.51,(192,210,231),1,c.LINE_AA)
    clips[key].append(part)
 np.savetxt(R/'aperture.csv',rows,delimiter=',',fmt='%.5f')
 np.savetxt(R/'registration.csv',motion,delimiter=',',fmt='%.5f')
 np.savetxt(R/'light.csv',samples,delimiter=',',fmt='%.5f')
 for key,batch in clips.items():
  for i in (0,12):
   chunk=batch[i:i+12]
   save(R/(key+str(i)+'.jpg'),np.vstack([np.hstack(chunk[j:j+3]) for j in range(0,len(chunk),3)]))
if __name__=='__main__':extract()
