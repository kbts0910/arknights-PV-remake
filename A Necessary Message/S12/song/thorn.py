"""Measure the separate motion of the dark ornaments in the wide shot."""
from colour import *
from pigment import *
RECT=(1210,0,1810,1080)
def ratio(n,v,scale=2):
 m=local('C',n)
 screen0=area(v,(W//scale,H//scale))
 abridged=chain(sr(1./scale),move(-.5*(scale-1),-.5*(scale-1)),m)
 base=warp(material(),abridged,(W//scale,H//scale))
 sx,sy=pupil('C',n)
 if n>=4502:base=u8(U(base)+U([3.,11.,16.])*fade(float(n),4498.,4518.))
 source=U(gray(screen0))
 ref=U(gray(wave(base,(sx/scale,sy/scale))))
 # Estimate the drop in luminance. Exclude orange, white and warm sienna.
 b,g,r=cv.split(U(screen0))
 visible=fade(ref,74.,145.)
 orange0=fade(r-b,98.,31.)*fade(r-g,80.,24.)
 darkness=fade(source,163.,48.)
 dark=clip((ref-source-8.)/np.maximum(42.,ref-32.))
 return blur((dark*(.16+.84*darkness)*visible*orange0),.92)
def sketch():
 ids=[4417,4418,4421,4425,4430,4439,4449,4460,4469,4470,4472,4476,4485,4498,4502,4510,4516,4518,4520]
 sets=[]
 for n,v in grab(ids):
  z=ratio(n,v)
  g=cv.cvtColor(u8(z*255.),cv.COLOR_GRAY2BGR)
  t=np.hstack([g[:,62:333],g[:,599:881]])
  sets.append(block(t,n,303))
  if len(sets)%4==0 or n==ids[-1]:
   while len(sets)%4:sets.append(np.zeros_like(sets[0]))
   dump('thorn_motion',np.vstack([np.hstack(sets[j:j+4]) for j in range(0,len(sets),4)]))
  if n in (4460,4498,4510):grid(g,'thorn%d'%n,(0,0,W,H),100,1392)
if __name__=='__main__':sketch()
