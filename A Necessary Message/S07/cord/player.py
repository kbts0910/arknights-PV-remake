"""Aperture composite for the cord, including the two lens passes."""
from Studio.layers import Scene,textures,draw
from Studio.source import ROOT,np
from Studio.silklight import relight
from .study import step
from functools import lru_cache
@lru_cache(1)
def elements():return Scene(['S07/cord/layers.json','S07/cord/eyeink/layers.json'],origin=0,h=1080)
def render(n,base=None):
 if base is None:base=np.zeros((1080,1920,3),np.uint8)
 for obj,pose in elements().byframe[n]:
  if pose[3]>.0001:draw(base,textures.get(obj['file']),pose,0)
 relight(base[132:948],n-int(step(n)==step(n-1)),'cord')
 return base
