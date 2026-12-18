"""The still silhouette in the raked light.
All details are positioned using the same perspective camera as the snow."""
from .rig import *
OX=865;OY=388;W=264;H=259
def lattice():
 return np.meshgrid(np.arange(OX,OX+W,dtype='float32'),np.arange(OY,OY+H,dtype='float32'))
def study(n):
 x,y=lattice()
 u,v=project(n,x,y,1.)
 q=c.remap(frame(n),u.astype('float32'),v.astype('float32'),c.INTER_LINEAR,borderMode=c.BORDER_CONSTANT)
 return q
def mask(q):
 x,y=lattice()
 grey=q[:,:,1].astype('float32')
 # The left foot and the floating tips need a separate matte. Thresholds
 # are local to each anatomical height, not a dark key across the background.
 inside=(grey>7)&(grey<78.+23.*ease(531.-y,8.,109.)-31.*ease(y,511.,582.))
 inside&=(y>=405)&(y<=625)&(x>=895)&(x<1116)&(np.abs(962-x)<np.interp(y,[405,449,478,509,551,571,597,603,626],[32,36,133,161,168,125,80,15,15]))
 return inside
def analyze():
 ref=study(REF)
 a=ref.copy()
 for x in range(0,W,10):
  c.line(a,(x,0),(x,H-1),(80,107,131),1)
  if x%20==0:
   for y in (15,165,251):c.putText(a,str(x),(x,y),0,.28,(167,218,248),1,c.LINE_AA)
 for y in range(0,H,10):
  c.line(a,(0,y),(W-1,y),(82,110,105),1)
  if y%20==0:
   for x in (0,223):c.putText(a,str(y),(x+2,y+1),0,.35,(211,211,211),1,c.LINE_AA)
 save(S/'profile.jpg',fit(np.hstack([a,ref]),2.4))
 p=mask(ref)
 out=[];edges=[];fibre=[]
 for n in range(4911,END,5):
  q=study(n)
  now=mask(q)
  e=np.zeros_like(q);e[p]=[118,118,118]
  e[p&~now]=[100,128,246]
  e[now&~p]=[247,178,79]
  f=u8((q[47:123,87:].astype('float32')-23.)*1.58)
  c.putText(f,str(n),(4,20),0,.46,(66,91,196),1,c.LINE_AA)
  c.putText(q,str(n),(5,22),0,.54,(66,91,196),1,c.LINE_AA)
  out.append(q);edges.append(e);fibre.append(f)
 for seq,name,j in [(out,'person',6),(edges,'check',6),(fibre,'filament',6)]:
  seq.extend([np.zeros_like(seq[0])]*(-len(seq)%j))
  save(S/(name+'.jpg'),np.vstack([np.hstack(seq[i:i+j]) for i in range(0,len(seq),j)]))
if __name__=='__main__':analyze()
