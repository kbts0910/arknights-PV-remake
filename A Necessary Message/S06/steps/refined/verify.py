from pathlib import Path
import sys, json, copy
HOME=Path(__file__).resolve().parent
TOP=HOME.parents[2]
sys.path.insert(0,str(TOP))
from Studio.source import *
from Studio.layers import Scene,draw,textures
c.setNumThreads(2)
MAN=json.loads((HOME.parent/'layers.json').read_text(encoding='utf-8-sig'))
original=Scene([HOME.parent/'layers.json'],origin=0,h=1080)
parts={o['name']:o for o in MAN['layers']}
def part(n,side):
 o=parts[side+'_'+str(n)]
 return read(TOP/o['file']),int(o['keys'][0][1]),int(o['keys'][0][2])+124

def proof(ns):
 new=Scene([HOME/'layers.json'],origin=0,h=1080)
 for n,frame in grab(sorted(ns),False):
  ref=frame[132:948]
  before=original.render(n)[132:948]
  after=new.render(n)[132:948]
  errors=[c.absdiff(ref,x) for x in [before,after]]
  side='L' if 2438<=n<=2449 else 'R'
  k=n-int(n in [2442,2466])
  a,x,y=part(k,side)
  yy,xx=np.where(a[:,:,3]>100)
  m=yy.max();tail=xx[yy>m-35]+x;foot=int(round((tail.min()+tail.max())/2))
  b,X,Y=part(k,'R')
  isleg=(b[:,:,2].astype(float)-b[:,:,0]>25)&(b[:,:,3]>100)
  leg=np.where(isleg)[0]
  top=int(leg.max()) if len(leg) else 0
  xc=int(X+np.median(np.where(isleg)[1])) if top else 1080
  regions=[(0,1920,0,816),(xc-118,xc+118,0,max(44,top+30)),(foot-110,foot+110,max(0,m-155),m+14),(foot-138,foot+138,m-10 if k<2456 else m-108,816)]
  vals=[tuple(round(float(d[y1:y2,x1:x2].mean()),2) for d in errors) for (x1,x2,y1,y2) in regions]
  print(n,*vals,flush=True)
  if n in [2422,2444,2463]:
   save(HOME/f'review/full{n}.jpg',np.vstack((frame,new.render(n))))
   save(HOME/f'review/trio{n}.jpg',np.hstack([im[:,610:1280] for im in [ref,before,after]]))
  def crop(im):
   q=im[max(0,min(816-244,m+y-164)):min(816,max(244,m+y+80)),foot-140:foot+140].copy()
   u=im[:244,xc-125:xc+125].copy()
   return np.hstack((q,u))
  tile=np.hstack((crop(ref),crop(after)))
  c.putText(tile,str(n),(0,25),0,.7,(0,0,255),1,c.LINE_AA)
  save(HOME/f'review/d{n}.jpg',tile)
if __name__=='__main__':
 from S06.steps.refined.player import paint
 new=Scene([HOME/'layers.json'],origin=0,h=1080)
 assert len(new.layers)==len(original.layers)
 for o,p in zip(new.layers,original.layers):
  assert {e:o[e] for e in o if e!='file'}=={e:p[e] for e in p if e!='file'}
  assert (TOP/o['file']).is_file()
 print('All poses and ordering match',flush=True)
 proof([2422,2444,2463])
 for n in (2442,2466):
  d=c.absdiff(paint(n-1),paint(n))
  print('Hold',n,d.max(),d.mean(),flush=True)
  assert d.max()==0
 proof([2419,2420,2421,2423,2424,2425,2438,2439,2440,2441,2443,2445,2446,2447,2448,2449,2450,2452,2454,2456,2458,2460,2461,2462,2464,2465,2467,2468,2469,2470,2471])
