"""Studio renderer for the F2147–2415 painting, including both gates.

Import from the project directory with 'from S06.mural.player import render'.
This module never reads the reference video or review directory.
"""
from pathlib import Path
from functools import lru_cache
import json
import cv2 as cv,numpy as np
from Studio.layers import Scene,draw,textures
D=Path(__file__).resolve().parent
SIZE=(1920,1080)
XY=np.stack(np.meshgrid(np.arange(1920,dtype=np.float32),np.arange(1080,dtype=np.float32)),axis=2)
@lru_cache(1)
def resources():
 data=json.loads((D/'layers.json').read_text(encoding='utf8'))
 scene=Scene([data],origin=0,h=1080,bg=8)
 uv=np.load(str(D/'mesh.npz'))['uv']
 return scene,uv,data
def defocus(im,s):
 if s<.24:return im
 if s<=3.6:return cv.GaussianBlur(im,(0,0),s)
 div=2 if s<8. else 4
 half=cv.resize(im,(1920//div,1080//div),interpolation=cv.INTER_AREA)
 half=cv.GaussianBlur(half,(0,0),max(.5,(s/div)**2-.11)**.5)
 return cv.resize(half,SIZE,interpolation=cv.INTER_CUBIC)
# The print has a moving edge even while both baseline and camera hold still.
# Resolve that edge separately from the much slower field on the paint.
STOPPED=(2149,2173,2198,2222,2247,2271,2295,2320,2344,2369,2393)
@lru_cache(4)
def fibres(index):
 rng=np.random.default_rng(8348+index)
 warp=rng.standard_normal((82,149,2),dtype=np.float32)
 grain=rng.standard_normal((433,760),dtype=np.float32)
 return warp,grain
@lru_cache(1)
def flutter(n):
 t=(n-sum(1 for q in STOPPED if q<=n)-2259.)/3.9
 j=int(np.floor(t));fraction=t-j
 w,g=fibres(j);z,h=fibres(j+1)
 u,v=float(np.cos(fraction*np.pi*.5)),float(np.sin(fraction*np.pi*.5))
 flow=cv.resize(cv.addWeighted(w,u,z,v,0.),SIZE,interpolation=cv.INTER_CUBIC)
 noise=cv.resize(cv.addWeighted(g,u,h,v,0.),SIZE,interpolation=cv.INTER_LINEAR)
 return flow,noise
def grains(im,pose,kind,n):
 strength={'silver':.62,'Tomorrow':1.46,'Song':1.38,'blade':.34,'negative':.51}.get(kind)
 if strength is None:return im
 x=int(round(pose[0]));y=int(round(pose[1]+256.))
 h,w=im.shape[:2];ox=max(0,x);oy=max(0,y);r=min(1920,x+w);b=min(1080,y+h)
 if ox>=r or oy>=b:return im
 flow,noise=flutter(n)
 uv=flow[oy:b,ox:r];raw=im[:,:,3]
 xy=XY[oy-y:b-y,ox-x:r-x]
 warped=cv.remap(raw,xy+uv*strength,None,cv.INTER_LINEAR,borderMode=cv.BORDER_CONSTANT)
 d=cv.GaussianBlur(warped,(0,0),.83).astype(np.float32)/255.
 ink=d+noise[oy:b,ox:r]*(d*(1.-d))*1.75
 ink=np.clip(ink,0.,1.)
 texture=im.copy()
 alpha=cv.addWeighted(warped,.37,np.uint8(ink*255.+.5),.63,0.)
 texture[oy-y:b-y,ox-x:r-x,3]=alpha
 # The material is a single spot colour. The new dot field may cross transparent texels.
 where=(alpha>3)&(raw[oy-y:b-y,ox-x:r-x]==0)
 colour=[33,26,23] if kind=='negative' else [250,249,251]
 texture[oy-y:b-y,ox-x:r-x,:3][where]=colour
 return texture
def paint(im,entries,moving=None):
 for o,p in entries:
  if p is None or p[3]<=.0001:continue
  tex=textures.get(o['file'])
  if moving is not None and o.get('screen') and not o['name'].startswith('Black_exposure'):
   tex=grains(tex,p,o['screen'],moving)
  draw(im,tex,p,origin=0)
def compose(n,moving=False):
 scene,uv,data=resources()
 if not data['first']<=n<=data['last']:raise ValueError('mural expects 2147-2415')
 items=scene.byframe[n]
 im=np.full((1080,1920,3),8,np.uint8)
 paint(im,((o,p) for o,p in items if o['z']<10.))
 sigma=data['focus'].get(str(n),0.)
 if n<2316:
  grid=uv[n-data['first']]
  lookup=cv.resize(grid,SIZE,interpolation=cv.INTER_CUBIC)+XY
  im=cv.remap(im,lookup,None,cv.INTER_LINEAR,borderMode=cv.BORDER_REPLICATE)
  im=defocus(im,sigma)
 paint(im,((o,p) for o,p in items if 10.<=o['z']<22.),n if moving else None)
 if n>=2404:im=defocus(im,sigma)
 return im,items
def gates(im,items):
 paint(im,((o,p) for o,p in items if o['z']>=22.))
 return im
@lru_cache(1)
def optical():
 path=D/'lens.npz'
 if not path.is_file():return None
 with np.load(str(path)) as data:
  return data['disc'].astype(np.float32)/255.,data['lut'],data['lights'].astype(np.float32)
def diffusion(im,n):
 # Quarter-size lenses, restored to gate coordinates only at the last step.
 field,_,_=optical()
 d=field[n-2147]
 v=cv.resize(im[132:948],(480,204),interpolation=cv.INTER_AREA)
 a=cv.GaussianBlur(v,(0,0),1.99)
 b=cv.GaussianBlur(v,(0,0),3.72)
 w=cv.resize(d[:,:,1],(480,204),interpolation=cv.INTER_LINEAR)
 disc=cv.blendLinear(a,b,1.-w,w)
 return disc,d[:,:,0]
def develop(im,n):
 optics=optical()
 if optics is None:return im
 discs,curves,lights=optics;i=n-2147
 picture=im[132:948]
 if np.max(discs[i,:,:,0])>.061:
  small,alpha=diffusion(im,n)
  field=cv.resize(alpha,(1920,816),interpolation=cv.INTER_LINEAR)
  softened=cv.resize(small,(1920,816),interpolation=cv.INTER_CUBIC)
  picture[:]=cv.blendLinear(picture,softened,1.-field,field)
 picture[:]=cv.LUT(picture,curves[i])
 tint=cv.resize(lights[i],(1920,816),interpolation=cv.INTER_CUBIC)
 picture[:]=cv.add(picture,tint,dtype=cv.CV_8U)
 return im
def render(n):
 im,items=compose(n,moving=True)
 return gates(develop(im,n),items)
