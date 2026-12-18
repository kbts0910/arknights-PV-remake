"""Locate high-contrast type, the small inscriptions and overlaid ink."""
from palette import *
SAMPLES=[4521,4522,4523,4524,4526,4534,4549,4566,4571,4572,4573,4574,4575,4577,4581,4582,4595,4607,4618,4619,4620,4625,4631,4638,4644,4651,4661,4670,4671,4676,4681,4685,4686,4687,4688,4689,4690,4692,4693,4702,4713,4714,4763,4764,4765,4771,4808,4809,4810]
def paper(pic):
 b,g,r=c.split(pic)
 return np.uint8((b>174)&(g>192)&(r>208))
def ink(pic):
 b,g,r=c.split(pic)
 return np.uint8((r>155)&(c.subtract(r,g)>73)&(g<155)&(c.absdiff(g,b)<37))
def analysis():
 inspector=[]
 for n,pic in frames(SAMPLES):
  w=paper(pic);red=ink(pic)
  pieces=[]
  for label,m in [('p',w),('r',red)]:
   count,index,stats,centres=c.connectedComponentsWithStats(c.dilate(m,np.ones((3,5),'uint8')))
   large=sorted([s for s in stats[1:] if s[4]>850 and s[3]>44],key=lambda s:-s[4])
   pieces.append(label+' '+' '.join('%d,%d.%dx%d'%tuple(p[:4]) for p in sorted(large[:8],key=lambda s:s[0])))
  print(n,' | '.join(pieces),flush=True)
  light=fit(pic,.375)
  c.putText(light,str(n),(7,24),0,.66,(255,202,119),1,c.LINE_AA)
  inspector.append(light)
 for i in range(0,len(inspector),6):
  chunk=inspector[i:i+6]
  if len(chunk)%2:chunk.append(np.zeros_like(chunk[0]))
  save(R/('LetterProbe%d.jpg'%(i//6)),np.vstack([np.hstack(chunk[t:t+2]) for t in range(0,len(chunk),2)]))
if __name__=='__main__':analysis()
