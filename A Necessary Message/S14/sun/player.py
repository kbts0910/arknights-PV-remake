"""Production projection. Reads the art and physical camera only."""
from .floor import *
@lru_cache(1)
def final():
 return Scene([D/'layers.json'],origin=0,h=1080)
def relief(dst,o,p,n):
 return o.get('mesh')=='valley' and play(dst,o,p,n,origin=0)
def render(n):
 return final().render(n,relief)
