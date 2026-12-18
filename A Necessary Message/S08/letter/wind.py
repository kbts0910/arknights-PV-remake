"""Snow, reflected flashes and airborne paint ridges.
A narrow- and a broad-speed field drive the individual streaks. Recover
just their scattering densities from clean small sample apertures.
"""
from rig import *
from lights_study import mask,EXPOSE
from serifs import paths
import csv
# Aliases, pose number and position, radii, angle, master, opacity, broad velocity
SWEEPS=[
 ('junction',2957,654,113,93,22,31,.68),
 ('follower',2957,616,184,89,21,31,.54),
 ('underbar',2957,587,337,80,16,28,.53),
 ('edge',2937,441,119,84,31,26,.32),
 ('crossing',2903,484,705,121,31,30,.63),
 ('low',2927,832,658,110,22,27,.34),
 ('sleeve',2915,1448,129,91,33,32,.27),
 ('haze',2915,1043,369,111,46,29,.37),
 ('collar',2959,713,190,91,18,28,.63),
 ('under_rim',2959,688,532,86,19,30,.61),
 ('parallel',2959,653,594,82,19,31,.53),
 ('low_rim',2959,611,722,72,16,28,.48),
 ('lamp',2959,396,600,64,28,26,.32),
 ('reflection',2959,1117,677,73,33,31,.29)]
SLEET=[
 ('small_amber',2903,201,209,48,11,31,.77),
 ('wide_shard',2947,98,562,45,12,42,.87),
 ('white_shard',2947,76,613,43,11,42,1.),
 ('ice_chip',2903,133,605,34,15,33,.94),
 ('aqua_dash',2947,393,679,53,24,49,.50),
 ('aqua_bud',2903,203,654,53,20,-9,.32),
 ('petals',2903,238,725,46,28,-16,.74),
 ('little_spray',2876,28,445,31,21,-8,.78),
 ('lamp_spill',3031,130,330,23,7,22,.51),
 ('lamp_dust',3031,45,381,19,9,1,.58),
 ('lamp_flake',3031,228,371,20,8,58,.47),
 ('scar',2959,1883,447,35,12,40,.42),
 ('scar_side',2959,1736,737,42,16,33,.52),
 ('hood_sliver',2959,182,730,25,14,30,.47)]
def velocity(n,fast):
    if fast:return P((-6.52,3.78) if n<2959 else (-5.34,2.93))
    return P((-2.16,2.36) if n<2959 else (-1.73,1.65))
def shade(name):
    if name.startswith('aqua'):return P([164,172,125])
    if name in ('petals','little_spray'):return P([216,228,201])
    if name in ('scar','scar_side','lamp_spill','hood_sliver'):return P([224,227,216])
    if name in ('small_amber','lamp_dust','white_shard','wide_shard','ice_chip'):return P([239,239,242])
    return P([238,238,222])
def components(record):
    key,pose,x,y,r,t,angle,level=record
    d=float(np.deg2rad(angle))
    return np.cos(d),np.sin(d),r,t
def model(record,fast):
    key,pose,x,y,r,t,angle,level=record
    w=int(r+t+14)
    h=int(r*.8+t+7)
    u,v=coords(2*h,2*w)
    u-=w;v-=h
    co,si,_,_=components(record)
    axial=(co*u-si*v)/r
    cross=(si*u+co*v)/t
    radius=np.hypot(axial,cross)
    support=smooth((1.29-radius)/.45)
    template=level*np.exp(-1.72*(axial**2+abs(cross)**2.7))*support
    return P(support),P(template)
def light_alpha(wet,dry,tone):
    shade=tone-dry
    f=np.sum((wet-dry)*shade,axis=2)/np.maximum(1100.,np.sum(shade**2,axis=2))
    return unit(f)
def sample(n,x,y,w,h,frame):
    M=mat(w*.5-x,h*.5-y)
    return warp(frame,M,(w,h),interp=c.INTER_LINEAR)
def readjust(record,fast,pose,surface,wet,dry,allowed):
    key,n,x,y,r,t,angle,level=record
    support,template=model(record,fast)
    h,w=support.shape
    u,v=surface
    pigment=shade(key)
    margin=40 if fast else 18
    target=sample(pose,u,v,w+2*margin,h+2*margin,wet)
    under=sample(pose,u,v,w+2*margin,h+2*margin,dry)
    keep=sample(pose,u,v,w+2*margin,h+2*margin,allowed)
    glow=light_alpha(P(target),P(under),pigment)
    if fast:glow=blur(glow,2.)
    hit=c.matchTemplate(glow*keep,template,c.TM_CCOEFF_NORMED)
    _,good,_,(i,j)=c.minMaxLoc(hit)
    if good<.33:return None
    central=keep[j:j+h,i:i+w]
    valid=(template*central).sum()/np.maximum(1.,template.sum())
    if valid<.70:return None
    lifted=glow[j:j+h,i:i+w]*central*support
    uv=lifted[template>.55*level]
    if not uv.size:return None
    return [u+i-margin,v+j-margin,good,valid,np.mean(uv),np.max(lifted)]
def measure():
    plates=[read(MATS/f'paint_{i}.png') for i in [0,1]]
    timeline=sorted(set(EXPOSE)|{d[1] for d in SWEEPS+SLEET})
    lines=paths()
    rows=[]
    for n,frame in grab(timeline,crop=False):
        dry=screen(n,plates[phase(n)])
        wet=frame[132:948]
        valid=mask(n,wet[:,:,1],lines)
        for fast,items in [(True,SWEEPS),(False,SLEET)]:
            for record in items:
                key,origin,x,y,*_=record
                if phase(n)!=phase(origin):continue
                shift=velocity(n,fast)*(tick(n)-tick(origin))
                center=P([x,y])+shift
                if not -60.<center[1]<873:continue
                details=readjust(record,fast,n,center,wet,dry,valid)
                if details is not None:
                    rows.append([key,n,*np.round(details,4).tolist()])
        print(n,flush=True)
    with (TRACK/'weather.csv').open('w',newline='') as stream:
        w=csv.writer(stream)
        w.writerow(['brush','frame','x','y','fit','valid','mean','peak'])
        w.writerows(rows)
if __name__=='__main__':measure()
