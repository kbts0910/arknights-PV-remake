"""The citadel. Authoring coordinates are relative to y=132.
The glyphs, the skyline, the masonry, the approaching traveller,
and the lower flare are on separate optical planes."""
from Studio.layers import *
from functools import lru_cache
from scipy.interpolate import PchipInterpolator as curve
from scipy.ndimage import gaussian_filter1d
D=ROOT/'S13/gate';S=D/'study';S.mkdir(parents=True,exist_ok=True)
A=D/'art';A.mkdir(exist_ok=True)
@lru_cache(1)
def film():return footage(4811,4895,(0,-124,1920,816))
def frame(n):return film()[n-4811]
def light(a):return c.cvtColor(a,c.COLOR_BGR2GRAY)
def ease(x,a,b):
 t=unit((x-a)/(b-a))
 return t*t*(3.-2.*t)
def interp(seq,n):return np.interp(n,*np.array(seq).T)
def analyze():
 rows=[]
 for n in range(4811,4895):
  a=frame(n);v=light(a)
  raw=a.astype('float32')
  b,g,r=raw.transpose(2,0,1)
  d=c.absdiff(a,frame(max(n-1,4811)))
  white=(v>171).sum();red=((r>88.)&(r-1.4*g>34.)).sum()
  air=raw[:220].mean((0,1));wall=raw[540:755,70:652].mean((0,1))
  if n in (4811,4814,4822,4830,4837,4845,4851,4855,4858,4860,4862,4864,4866,4873,4876,4879,4881,4883,4884,4886,4890,4894):
   save(S/f'raw_{n}.jpg',a)
  rows.append([n,d.mean(),(d>9).mean(),white,red,*air,*wall])
 np.savetxt(S/'gates.csv',np.array(rows),delimiter=',',fmt='%.5f',header='n,change,mask,white,red,airB,airG,airR,wallB,wallG,wallR')
def layout():
 cols=[]
 for n in range(4811,4883,3):
  a=frame(n)[160:816,631:1291]
  im=np.minimum(a.astype('float32')*3.,255.)
  t=fit(u8(im),.46)
  c.putText(t,str(n),(9,32),0,.68,(46,107,233),2,c.LINE_AA)
  cols.append(t)
 save(S/'figure.jpg',np.vstack([np.hstack(cols[i:i+6]) for i in range(0,len(cols),6)]))
def stripes():
 im=np.stack([frame(n) for n in range(4811,4885)])[:,::3,::4,:]
 out=[]
 for x in [144,512,886,942,1170,1430,1620,1818]:
  r=im[:,:,x//4-2:x//4+2].mean(axis=2)
  out.append(u8(c.resize(r,(816,146))*2.15))
 save(S/'slit.jpg',np.vstack(out))
if __name__=='__main__':
 analyze();layout();stripes()
