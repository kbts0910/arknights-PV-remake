"""Compile the independent exposure, scenery, edging and lettering cels.
A default run uses only local layers, controls and paint. --rebuild
repeats source calibration and material creation at project root.
"""
import sys,os,subprocess,re,math
sys.dont_write_bytecode=True
from painter import *
from Studio.layers import state,floats
LEAD=ROOT/'S12'/'song'
INSCRIPTIONS=['kings','worlds','kingdoms','copper']
PARTS=['flash','turn','profile','iris','fortress','camp','details','warmth','embers','flames',*INSCRIPTIONS,'lead']
PIPELINE=['survey.py','landmarks.py','motion.py','anchor.py','calibrate.py','landscape.py',
    'outer.py','outerpaint.py','boards.py','shutter.py','retouch.py','cels.py',
    'filigree.py','flash.py','press.py','letterpath.py','forms.py','details.py','embers.py','words.py','copper.py']
CONFIG=BASE/'layout_controls.json'
def file_for(part):
    return LEAD/'lead.json' if part=='lead' else BASE/(part+'.json')
def label(obj):
    return re.sub(r'_(?:still|[0-9]+)(?:_[0-9]+)?$', '',obj['name'])
def word(obj):return label(obj)
def knobs():
    neutral=dict(dx=0.,dy=0.,scale=1.,alpha=1.,ccw=0.,pivot=[960.,540.])
    items=set()
    names=set()
    for section in PARTS:
        for row in initial(file_for(section)):
            if section in INSCRIPTIONS:names.add(word(row))
            elif section!='lead':items.add(label(row))
    defaults={'parts':{m:dict(neutral) for m in PARTS},
              'planes':{m:dict(neutral) for m in sorted(items)},
              'type':{m:dict(neutral) for m in sorted(names)}}
    if not CONFIG.exists():CONFIG.write_text(json.dumps(defaults,indent=2))
    current=json.loads(CONFIG.read_text())
    for section,values in defaults.items():
        for key,default in values.items():current.setdefault(section,{}).setdefault(key,default)
    if len(current['parts'])>len(json.loads(CONFIG.read_text())['parts']):
        CONFIG.write_text(json.dumps(current,indent=2))
    return current
def offset(keys,control):
    if not control:return keys
    shift=P([control.get('dx',0.),control.get('dy',0.)])
    mag=float(control.get('scale',1.))
    opacity=float(control.get('alpha',1.))
    angle=float(control.get('ccw',0.))
    if opacity==1. and not np.any(shift) and mag==1. and angle==0.:return keys
    matrix=c.getRotationMatrix2D((0.,0.),angle,mag)[:,:2]
    origin=P(control.get('pivot',[960.,540.]))
    out=[]
    for n,x,y,s,a,r in keys:
        destination=origin+shift+matrix@(P([x,y+256.])-origin)
        out.append(floats([n,destination[0],destination[1]-256.,s*mag,unit(a*opacity),r+angle]))
    return out
P=np.float64
def hold_poses(keys):
    # The optical rim is interpolated, as are several multi-frame curves.
    # Pin their held exposures explicitly so a repeated film frame is exact.
    result={k[0]:k[1:] for k in keys}
    lo,hi=keys[0][0],keys[-1][0]
    for n in HOLDS:
        if not lo<=n<=hi+1:continue
        for t in (n-1,n+1):
            if lo<=t<=hi:result[t]=state(keys,t)
        if lo<=n-1<=hi:
            result[n]=state(keys,n-1)
        elif lo==n:
            result[n]=list(keys[0][1:])
            result[n][3]=0.
    return [floats([n,*result[n]]) for n in sorted(result)]
def assemble(target='layers.json'):
    cfg=knobs()
    name_map={}
    all_rows=[]
    files=set()
    ids=set()
    for part in PARTS:
        rows=initial(file_for(part))
        print('%-22s %4d'%(part,len(rows)),flush=True)
        for item in rows:
            if item['name'] in ids:raise ValueError('duplicate name: '+item['name'])
            ids.add(item['name'])
            path=(ROOT/item['file']).resolve()
            allowed=LEAD/'art' if part=='lead' else ART
            if allowed not in path.parents or not path.is_file():raise ValueError(str(path))
            if part=='lead':
                if any(k[0]!=4327 for k in item['keys']) or item['z']<150.:raise ValueError(item['name'])
            if 'study' in path.parts or 'camera' in path.parts or 'material' in path.parts:raise ValueError('survey requested as art')
            files.add(path)
            keys=offset(item['keys'],cfg['parts'].get(part))
            keys=offset(keys,cfg['planes'].get(label(item)))
            if part in INSCRIPTIONS:keys=offset(keys,cfg['type'].get(word(item)))
            item['keys']=keys=hold_poses(keys)
            assert START<=keys[0][0]<=keys[-1][0]<=END,item
            assert all(b[0]>a[0] for a,b in zip(keys,keys[1:])),item
            assert all(np.isfinite(k).all() and len(k)==6 and k[3]>0. and 0.<=k[4]<=1. for k in keys),item
            all_rows.append(item)
        name_map[part]=len(rows)
    layers=sorted(all_rows,key=lambda r:r['z'])
    byframe={n:0 for n in range(START,END+1)}
    for row in layers:
        for n in range(row['keys'][0][0],row['keys'][-1][0]+1):
            byframe[n]+=1
    assert min(byframe.values())>3
    target=BASE/target
    out=json.dumps(dict(layers=layers),ensure_ascii=False,separators=(',',':'),allow_nan=False)
    temporary=target.with_suffix('.partial')
    temporary.write_text(out,encoding='utf8')
    temporary.replace(target)
    print('OUTPUT',target.name,len(layers),'tracks',len(files),'textures',
      round(sum(p.stat().st_size for p in files)/1048576,2),'MiB',min(byframe.values()),max(byframe.values()),'simultaneous')
def invoke(file):
    env=dict(os.environ)
    env['PYTHONPATH']=str(ROOT/'.tools')+os.pathsep+env.get('PYTHONPATH','')
    env['PYTHONUTF8']='1'
    env['PYTHONDONTWRITEBYTECODE']='1'
    print('RUN',file,flush=True)
    subprocess.run([sys.executable,'-B',str(BASE/file)],cwd=ROOT,env=env,check=True)
if __name__=='__main__':
    if '--rebuild' in sys.argv:
        for file in PIPELINE:invoke(file)
    assemble('draft.json' if '--draft' in sys.argv else 'layers.json')
    if '--check' in sys.argv:
        if '--draft' in sys.argv:subprocess.run([sys.executable,'-B',str(BASE/'proof.py'),'--draft'],cwd=ROOT,check=True)
        else:invoke('proof.py')
