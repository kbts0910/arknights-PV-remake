"""S03 refined manual transition. Public signature matches the original
transfer module. Only authored layers and brush pressure are read here."""
from functools import lru_cache
from pathlib import Path
from Studio.layers import Scene,draw,textures
from Studio.source import c,np
D=Path(__file__).resolve().parent
@lru_cache(1)
def coating():
    return Scene([D/'layers.json'],origin=132,h=816)
def render(n,old,now):
    if n<1098:return old
    if n>=1119:return now
    if n<=1110:
        pressure=textures.get(D/'brush'/f'brush_{n}.png').astype(np.float32)*(1./255.)
        out=c.blendLinear(old,now,1.-pressure,pressure)
    else:
        out=now.copy()
    for layer,key in coating().byframe[n]:
        draw(out,textures.get(layer['file']),key,132)
    return out
