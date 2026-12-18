"""Normalized colour continuation through broad occlusions."""
from exposure import *
def carry(pic,known):
    current=np.float32(known).copy()
    light=pic.astype('float32')*current[:,:,None]
    levels=[]
    while min(current.shape)>3:
        levels.append((current,light))
        current=c.pyrDown(current)
        light=c.pyrDown(light)
    base=light.sum((0,1))/max(.00001,float(current.sum()))
    result=np.zeros_like(light)+base
    for weight,pigment in reversed(levels):
        value=pigment/np.maximum(.0001,weight[:,:,None])
        gain=smooth((weight-.012)/.76)
        rest=c.pyrUp(result,dstsize=(weight.shape[1],weight.shape[0]))
        result=rest+(value-rest)*gain[:,:,None]
    return result
def wash_through(pic,known,radius=12.):
    mask=np.float32(known)
    values=carry(pic,known)
    over=blur(values,radius)
    g=blur(mask,radius*.42)
    return over+(values-over)*g[:,:,None]
