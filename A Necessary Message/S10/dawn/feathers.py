"""Bake just geometry and keys for an editable 3-D scene.
Blender needs no copy of scipy, cv2 or the source film."""
from .flight import *
import hashlib
def solid(v):
 points=[];face=[];parts={};sz=0
 for title,(P,F) in geometry(pose(v)).items():
  points.append(P)
  face.extend([[x+sz for x in t] for t in F])
  parts[title]=[sz,len(P)]
  sz+=len(P)
 return np.vstack(points)*np.float32([[.01,-.01,.01]]),face,parts
def depth(k):
 if k in GUIDES:return {'Lead':6.,'North':2.5,'South':2.4,'East':-.4,'Edge':5.,'Near':9.}[k]
 return -2.-(smid(k)%8)*.68
def drawing(k,n):
 # Translate the camera path once per exposure; carry holds through
 # the shorter interval between adjacent mesh keys.
 n=n-int(n in HOLDS)
 return path(k,max(first(k),n))
def keys(k):
 times=exposures(first(k),3912)
 keep=set(times[::2 if k in GUIDES else 5]+[times[-1]])
 # Add a key at any pose with more than 1.5px of error in the projected wrist.
 z=np.array([drawing(k,n) for n in times]);s=z[:,2]
 for j in (4,5,9,10):
  key=sorted(keep)
  p=np.array([drawing(k,n)[j] for n in key])
  diff=np.abs(np.interp(times,key,p)-z[:,j])*s
  keep.update(n for n,w in zip(times,diff) if w>1.51)
 return sorted(keep)
def bake():
 doc={};assets={}
 for k in SHOTS:
  t=keys(k)
  v=[]
  for n in t:
   pts,faces,grp=solid(drawing(k,n)[3:]);v.append(pts)
  motion=[]
  clock=np.array([draw_no(n) for n in t])
  for n in range(first(k),3912):
   x,y,s=drawing(k,n)[:3]
   blend=np.interp(draw_no(n),clock,np.arange(len(t)))
   weight=unit(level(k,n)/max(7.,max(level(k,p) for p in t)))
   motion.append([n,.01*(x-960.),.01*(408.-y),depth(k),s,blend,weight])
  doc[k]=dict(poses=t,motion=motion)
  assets[k]=np.asarray(v,dtype='float32')
  print(k,len(t),flush=True)
 payload={'faces':faces,'groups':grp,'tracks':doc}
 (D/'aviary.json').write_text(json.dumps(payload,ensure_ascii=False),encoding='utf8')
 np.savez_compressed(D/'aviary.npz',**assets)
if __name__=='__main__':bake()
