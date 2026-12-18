"""Replacement for S06.steps.stitch.paint. Keep gate, z and all exposure keys."""
from pathlib import Path
import functools
import numpy as np
from Studio.layers import Scene,draw,textures
@functools.lru_cache(1)
def stack():
 return Scene([Path(__file__).resolve().parent/'layers.json'],origin=0,h=1080)
def paint(n,base=None):
 if base is None:base=np.zeros((1080,1920,3),'uint8')
 for o,p in stack().byframe[n]:
  if p[3]>.0001:draw(base,textures.get(o['file']),p,0)
 return base
