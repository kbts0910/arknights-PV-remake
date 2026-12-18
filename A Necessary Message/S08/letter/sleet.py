"""Editable passing streaks, snow clumps and suspended droplets.
Sampled materials are monochrome scattering masks, tinted independently.
"""
from wind import *

CONFIG=BASE/'wind_settings.json'
MOVES=[P([-6.88,3.89]),P([-5.60,2.88]),P([-2.15,2.42]),P([-1.762,1.693])]
# The folded page catches a broad glow and a slightly offset ghost.
CUSTOM={
 'junction':(2957,662,113,106,23,31,.66),
 'follower':(2957,628,188,104,22,31,.59),
 'underbar':(2927,773,228,92,18,29,.59),
 'edge':(2937,442,115,99,30,28,.32),
 'crossing':(2903,494,699,121,29,30,.71),
 'low':(2927,827,666,119,24,29,.34),
 'sleeve':(2915,1440,135,91,33,32,.28),
 'haze':(2915,1044,377,99,48,28,.39),
 'collar':(2959,717,188,94,17,28,.66),
 'under_rim':(2959,696,537,92,19,29,.65),
 'parallel':(2959,648,598,89,17,29,.56),
 'low_rim':(2959,633,719,88,17,28,.51),
 'lamp':(2959,404,603,76,32,26,.38),
 'reflection':(2959,1117,676,88,24,30,.26),
 'ice_chip':(2903,134,605,36,14,33,.94),
 'wide_shard':(2947,98,566,49,15,41,.98),
 'white_shard':(2947,70,620,43,11,42,1.),
 'aqua_dash':(2947,398,675,50,21,48,.57),
 'aqua_bud':(2947,123,754,54,24,-9,.46),
 'little_spray':(2876,28,453,28,22,-8,.68),
 'scar':(2959,1881,448,39,14,40,.42),
 'scar_side':(2959,1737,736,40,18,34,.51),
 'hood_sliver':(2959,177,734,26,12,29,.75)}
ATTENUATION={
 'low':{2876:.33,2903:.52,2918:.77,2927:.68,2947:.53,2957:.75},
 'aqua_dash':{2876:.76,2903:.79,2935:.84,2957:.74},
 'aqua_bud':{2876:.85,2922:.84,2957:.78},
 'parallel':{2959:1.,2974:1.,3006:.89,3045:.86,3061:.78},
 'under_rim':{2959:1.,2974:.92,3006:.89,3045:.86,3061:.78},
 'white_shard':{2876:.86,2935:.84,2957:.93},
 'wide_shard':{2876:.85,2947:.83,2957:.88},
 'haze':{2876:.84,2900:1.,2929:1.,2947:.82,2957:.65},
 'sleeve':{2876:.46,2912:.58,2927:.72,2957:1.},
 'crossing':{2876:1.,2903:.94,2927:.97,2957:.83},
 'collar':{2959:1.,3019:1.,3043:.82,3061:.67},
 'ice_chip':{2876:.93,2912:.88,2957:.81},
 'lamp_flake':{2959:1.,3043:.96,3061:.18},
 'lamp_dust':{2959:1.,3031:1.,3055:.22,3061:.08}}
def configuration():
    if not CONFIG.exists():
        data={}
        for item in SWEEPS+SLEET:
            key=item[0]
            pose,x,y,r,t,angle,level=CUSTOM.get(key,item[1:])
            speed=MOVES[phase(pose)+(0 if item in SWEEPS else 2)]
            data[key]=dict(velocity=np.round(speed.astype(float),4).tolist(),offset=[0.,0.],
                opacity=1.,radius=1.,angle=0.,tint=shade(key).tolist())
        CONFIG.write_text(json.dumps(data,indent=2))
    return json.loads(CONFIG.read_text())
def alpha_map(current,frame,panel,fast):
    key,n,x,y,r,t,angle,level=current
    support,proxy=model(current,fast)
    h,w=support.shape
    sample_layer=lambda f:P(sample(n,x,y,w,h,f))
    glow=light_alpha(sample_layer(frame),sample_layer(panel),shade(key))
    if fast:
        # Scatter through ground glass. Tint and thickness are art controls.
        measured=blur(glow,2.9)*support
        if key in ('haze','reflection','sleeve'):density=proxy*.83+measured*.17
        elif key=='low':density=proxy*.51+measured*.49
        else:density=proxy*.27+measured*.73
        density=unit(blur(density,1.05))
    else:
        density=support*unit(glow*1.04)
        density*=smooth((density-.027)/.083)
        if key in ('white_shard','wide_shard','ice_chip'):
            density=unit(density*1.12)
        if key=='wide_shard':density=blur(density,.42)
    density*=smooth((support-.01)/.16)
    return density
def track(current,cfg,w,h):
    key,n,x,y,r,t,angle,level=current
    start,stop=SECTION[phase(n)]
    speed=P(cfg['velocity'])
    center=P([x,y])+P(cfg['offset'])
    angles=float(cfg['angle'])
    scale=float(cfg['radius'])
    shift=c.getRotationMatrix2D((0.,0.),angles,scale)[:,:2]@P([w/2.,h/2.])
    curve=ATTENUATION.get(key,{start:1.,stop:1.})
    result=[]
    for i in sorted(set(ends(phase(n)))|set(curve)):
        px,py=center+(tick(i)-tick(n))*speed-shift
        gain=nmap(i,curve)*float(cfg['opacity'])
        result.append([i,px,py+132.,scale,unit(gain),angles])
    return result
def paint():
    cfg=configuration()
    plates=[read(MATS/f'paint_{i}.png') for i in (0,1)]
    sweeps=Board();flecks=Board()
    brushes=[(record[0],*CUSTOM.get(record[0],record[1:])) for record in SWEEPS+SLEET]
    pulse={rec[0] for rec in SWEEPS}
    instants=sorted({d[1] for d in brushes})
    for n,im in grab(instants,crop=False):
        base=screen(n,plates[phase(n)])
        for record in brushes:
            key=record[0]
            if record[1]!=n:continue
            fast=key in pulse
            tone=P(cfg[key]['tint'])
            a=alpha_map(record,im[132:948],base,fast)
            h,w=a.shape
            keys=track(record,cfg[key],w,h)
            camera,z=(sweeps,65) if fast else (flecks,68)
            camera.put(('sweep_' if fast else 'sleet_')+key,z,encode(tone,a),keys,trim=False)
            print(n,key,int(a.sum()),round(float(a.max()),3),flush=True)
    sweeps.marked('sweeps');flecks.marked('flecks')
if __name__=='__main__':paint()
