"""One unbroken comparison, followed by one clean run at source cadence."""
import sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'film'))
from timeline import CUTS,ROOT,SHOTS,MASTER,DURATION,FPS,shot_at,ranges
CACHE=ROOT/'cache/showcase'
WORK=CACHE/'views'
OUT=ROOT/'renders/Visit-Bilibili.mp4'
REMAKE=ROOT/'renders/Visit-Full.mp4'
ORIGINAL=ROOT/'reference/source.mp4'
PROGRAM='莱茵生命：访问'
NAMES=dict(zip(SHOTS,(
 '片头','身份验证','光学档案','实验室','科室检索','总辖构件科','结构科','能量科','源石技艺应用科','生态科','科学考察科',
 '档案回环','莱茵生命','权限检索','海顿制药','药品','细胞观察','机密档案','墨滴','转移记录','访问中止','片尾')))
assert len(NAMES)==len(SHOTS)
PORTRAITS=dict(structure='parvis',energy='clooney',originium='dorothy',ecology='muelsyse')
PROFILES={*PORTRAITS,'expedition','kristen'}
FIXED={'preface','directory','emblem','interface','cells','incident','ink','warning','outro',*PROFILES}
# One 16:9 gate per window. Caption rails sit clear of the picture.
PW,PH=1792,1008
CW,CH=1920,1080
BAND=CH-PH
def pick(f):
    if 5176<=f<=5214:return 'bound' if f>=5196 else 'expedition'
    if 5922<=f<=5965:return 'emblem' if f>=5944 else 'bound'
    if 7200<=f<=7201:return 'ink' if f==7200 else 'incident'
    if f==7280:return 'ink'
    shots=shot_at(f)
    if len(shots)!=1:raise ValueError((f,shots))
    return shots[0]
def chapter(f):
    k=pick(f)
    if k=='visit':
        if f>=893:return '解密'
        if f>=749:return '提取档案'
        if f>=673:return '档案阵列'
    if k=='bound' and f>=5416:return '服务部门'
    return NAMES[k]
def tc(f):
    return f'{f//1500:02}:{f//25%60:02}:{f%25:02}'
def camera_state(k,f):
    if k in FIXED:return '固定机位'
    if k=='visit':return '移动机位' if f>=673 else '界面图层'
    if k=='bound':return '移动机位' if f<5416 else '固定机位'
    if k=='pills':return '正交变焦'
    if k in ('reels','transfer'):return '旋转台'
    return '移动机位'
def active(k):
    lo,hi=CUTS[k][:2]
    return [f for f in range(lo,hi+1) if pick(f)==k]
def frames_for(spec):
    if spec=='all':return range(DURATION)
    out=set()
    for s in spec.split(','):
        out.update(active(s) if s in SHOTS else ranges(s))
    return sorted(out)
if __name__=='__main__':
    assert sorted(f for k in SHOTS for f in active(k))==list(range(DURATION))
    print(DURATION,'frames',tc(DURATION),'x 2')
