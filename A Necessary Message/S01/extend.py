"""Append editable walking and wind cels. Input: scene.json and painted artwork."""
from pathlib import Path
import json, math, sys
import numpy as np
D = Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'.tools'))
import cv2 as cv
from steps import shot as foot
from coat import shot as cape
import inserts
scene = json.loads((D/'scene.json').read_text(encoding='utf-8-sig'))
scene['end'] = 499
scene['preview'] = 487
extra = D/'layout'
extra.mkdir(exist_ok=True)
tracks = {}
def key(name, file, z, n, x, y, s=1, a=1, r=0, wind=None):
    row = tracks.setdefault(name, dict(name=name,file=file,z=z,keys=[]))
    row["keys"].append([n,round(x,5),round(y+256,5),s,round(float(a),6),r])
    if wind is not None: row['wind'] = wind

def save(name,img):
    if not cv.imwrite(str(extra/(name+'.png')),img):
        raise RuntimeError(name)
save('paper',cv.copyMakeBorder(foot.asset('paper'),0,0,711,995,cv.BORDER_REFLECT_101))
for name in {item[0] for cue in foot.CUES.values() for item in cue}:
    save(name,cv.copyMakeBorder(foot.asset(name),124,0,0,0,cv.BORDER_REFLECT_101))

def step_layer(keyname,idx,n,opacity,sprite,x,y,s,r,alpha):
    h,w = foot.asset(sprite).shape[:2]
    mat = cv.getRotationMatrix2D((w*.5,h*.5),r,s)
    ext = 0 if sprite=='wake' else 124
    ox,oy = mat[:,2]-mat[:,1]*ext
    f = 'steps/wake.png' if sprite=='wake' else 'layout/'+sprite+'.png'
    key(keyname,f,idx,n,x+ox,y+oy,s,alpha*opacity,r)

for n in range(352,456):
    k = foot.pose(n)
    opacity = np.interp(n,[351,352,356,359,362],[0,.27,.51,.8,1])
    key('C01_Paper','layout/paper.png',20,n,-((k*23)%425),0,a=opacity)
    cycle = foot.CUES[k]
    px = cycle[-1][1]+202
    for i in range(3):
        step_layer('C02_Print_'+str(i+1),21+i,n,opacity,'wake',px-195-i*211,163-i*123,1+i*.14,-19+7*i,.82-i*.07)
    for i,cel in enumerate(cycle):
        step_layer(f'C03_{k}_{i}_{cel[0]}',24+i,n,opacity,*cel)
    if cycle[-1][0] in ('toe','sole','plant','swing','heel'):
        step_layer(f'C04_Powder_{k}',26,n,opacity,'wake',px-108,260,1.28,-29,.35)

for n in range(408,500):
    i = max(0,np.searchsorted(cape.TIMES,n,side='right')-1)
    t = cape.TIMES[i]
    cel,dx,dy,curl,lower,tip = cape.POSE[i-14 if i>=14 else (i-14)%13]
    off = round(172+.93*(t-465)*cape.PARALLAX)
    trunk = round((490-t)*2.22*cape.PARALLAX)
    a = np.interp(n,[408,418,424,431,437,443,449,455,456],[.032,.19,.30,.37,.47,.56,.66,.78,1])
    if t in cape.locks:
        key('D01_Snow_clean','coat/separate/wash_paper.png',30,n,-off,0,a=a)
        key(f'D07_SkyInk_{t}',f'coat/accents/Sky_{t}.png',30.5,n,1060,0,a=a)
        for name,z in cape.stains(n):
            key(f'D13_{name}',f'coat/accents/{name}.png',z,n,cape.LEFT,0)
        for name,(l,top,r,b),z in cape.entries(t):
            key(f'D08_{name}_{t}',f'coat/accents/{name}_{t}.png',z,n,l,top,a=a)
    else:key('D01_Snow','coat/snow.png',30,n,-off,0,a=a)
    if t not in cape.locks:key('D02_Tree','coat/tree.png',31,n,trunk,0,a=a)
    if t in cape.locks:
        key(f'D03_Cape_{t}_{cel}',f'glaze/Right_{cel}.png',32,n,0,0,a=a,
            wind=[t,dx,dy,curl,lower,0,cape.WIND,0])
        key(f'D05_Locks_{t}',f'coat/separate/lock_{t}.png',33,n,900,0,a=a)
        if t in cape.gusts:
            key(f'D06_Brush_{t}',f'coat/separate/gust_{t}.png',34,n,900,0,a=a)
    else:
        key(f'D03_Cape_{t}_{cel}',f'coat/cloth_{cel}.png',32,n,0,0,a=a,
            wind=[t,dx,dy,curl,lower,tip,cape.WIND,cape.HAIR])
save('wash',np.full((560,1920,4),[227,227,227,255],np.uint8))
for n,density in [(351,0),(352,.06),(356,.19),(359,.08),(362,0),(407,0),(408,.07),(415,0),(427,.03),(437,0),(446,.06),(452,.05),(456,.2),(462,.14),(465,0)]:
    key('D04_Paper_light','layout/wash.png',36,n,0,0,a=density)
scene['layers']=inserts.trim(inserts.stack_early(scene['layers'])+inserts.apply(tracks.values(),True))+list(inserts.for_blender())
scene['markers'] = {'0':'Fade in','56':'Ridge','222':'Tree','352':'Footfalls','333':'Wind on rocks','402':'Wet ink','418':'Heel','434':'Straps','446':'Separate locks','456':'Cloak','471':'Border fragment','474':'Spindrift','477':'Red bristle','487':'Sky ink','490':'Snow gust'}
(D/'full.json').write_text(json.dumps(scene,ensure_ascii=False),encoding='utf-8')
print('New independent tracks:',len(tracks),'Total tracks:',len(scene['layers']))
