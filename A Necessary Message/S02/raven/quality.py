"""Measure paper, title and registration independently from the shutter-wide change."""
from proof import *
from lettering import dolly
def probes(y,light,dark,quiet,web):
 paper=y[quiet]
 amp=(y-cv.blur(y,(11,11)))[quiet]
 # inner counter minus the nearest rim of paper
 return [paper.mean(),paper.std(),amp.std(),y[light].mean(),y[dark].mean(),y[web].mean(),y[web].std(),np.median(y[web])]
def measure():
 a=collect(PARTS)
 times=[605,606,609,612,615,618,619,620,621,622,623,624,627,628,629,631,632,634,636,637,638,639,641,642,643,645,647,648,649,650,652,653,654,656,657,659,661,663,664,666,668,669,671,672,673,674,677,681,685,690,693,695,699,702,703,706,710,713,715,718,722,724,727,728,729,731,732,735,738,740,741,743,747,751,755,760,769,773,780,795,816,835,846]
 title=cv.imread(str(QA/'lettering.jpg'),0).astype(U)/255.
 p=cv.imread(str(QA/'density.jpg'),0).astype(U)/255.
 w=blur(p,6)
 core=(w>.21)&(Y>10)&(Y<61)&(X>120)&(X<1770)
 previous=None;rows=[]
 for n,im in wide(times):
  pred=render(a,n)
  ref=im[:,:,1].astype(U);new=pred[:,:,1].astype(U)
  region=np.zeros_like(p);region[TOP:TOP+560]=cv.warpAffine(title,dolly(n),(W,560))
  quiet=(Y>=12)&(Y<451)&(w<.012)&(cv.blur(region,(25,25))<.001)
  ext=cv.dilate(region,np.ones((17,17),'uint8'))>.23
  light=(region>.93)&(w<.013)
  dark=ext&(region<.03)&(w<.014)
  if n>665:quiet&=(ref>128)&(ref<247)
  else:quiet&=(ref>152)
  pair0=probes(ref,light,dark,quiet,core)
  pair1=probes(new,light,dark,quiet,core)
  delta=[0,0] if previous is None else [abs(a1-a0)[core].mean() for a0,a1 in zip(previous,(ref,new))]
  l,b=bounds2(im)
  rows.append([n,*pair0,*pair1,*delta,ref[l+2:b-2].mean(),new[l+2:b-2].mean(),abs(ref[l+2:b-2]-new[l+2:b-2]).mean()])
  previous=ref,new
  np.savetxt(str(QA/'quality.csv'),rows,fmt='%.4f',delimiter=',',header='frame,source paper,std,fine,text,edge,crest,std,median,new paper,std,fine,text,edge,crest,std,median,source delta,new delta,source total,new total,mae')
  if len(rows)%8==0:print(n,flush=True)
if __name__=='__main__':measure()
