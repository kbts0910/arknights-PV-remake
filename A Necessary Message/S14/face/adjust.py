"""Release otherwise hidden pigment when the editor moves the type or
optics. Default camera keys are kept unchanged. The source of the clean
extensions is the separately hand-retouched portrait in the edit deck."""
from lightplates import *
@lru_cache(1)
def extended():
    return read(BASE/'drawings/unlettered/Portrait.png')
def open_gaps(bare,n,mesh,camera,groups,parameters):
    amounts=[]
    for name,u,v in groups:
        x,y,s,p=parameters(name,n)
        exposure=np.clip(np.hypot(x,y)/11.+abs(s-1.)*66.+(1.-p),0.,1.)
        amounts.append((float(exposure),u,v))
    if max(t[0] for t in amounts)<.0001:return bare
    restore=glass(extended(),mesh,P(camera['soft'])/255.,P(camera['eye'])/255.)
    gain=np.zeros((H,W),np.float32)
    for fraction,x0,x1 in amounts:
        if fraction>.001:gain[120:394,x0:x1]=smooth(fraction)
    w=blur(gain,5.2)
    return c.blendLinear(restore,bare,w,1.-w)
def altered(p):
    u,v,s,q=p
    return abs(u)+abs(v)+abs(s-1.)+abs(q-1.)>.000001
def footprint(lights,settings):
    field=np.ones((RAD[1],RAD[0]),np.float32)
    for name,index,texture,x,y,k in lights:
        dx,dy,scale,opacity=settings.get(name,(0.,0.,1.,1.))
        if opacity<.0001:continue
        # Optical planes are padded so their radiance reaches the gate.
        # Convert the full canvas anchor into the same sampling convention.
        u=(x-960.)*scale+960.+dx
        v=(y-278.)*scale+278.+dy
        affine=P([[k*scale/4.,0.,(u+1.5)/4.],[0.,k*scale/4.,(v+1.5)/4.]])
        a=P(texture[:,:,3])*(opacity/255.)
        field*=1.-c.warpAffine(a,affine,RAD,flags=c.INTER_LINEAR)
    return 1.-field
def release(n,illuminated,dry,lights,parameters):
    # Re-evaluate the portion of the photographic response that is still
    # covered by an optical light. This allows removing a lamp without
    # leaving a brightly discolored shadow on the reconstructed substrate.
    if not lights:return illuminated
    settings={item[0]:parameters(item[0],n) for item in lights}
    if not any(altered(p) for p in settings.values()):return illuminated
    if max(v[-1] for v in settings.values())<.0001:return dry
    current=footprint(lights,{})
    updated=footprint(lights,settings)
    ratio=unit((updated+.012)/(current+.012))
    coverage=unit(zoom(blur(ratio,.86),D))
    return c.blendLinear(illuminated,dry,coverage,1.-coverage)
