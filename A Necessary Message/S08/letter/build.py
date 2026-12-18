"""Compile the S08 letter pair. A default run reads only editable local
materials and partial manifests. --rebuild redoes the sparse surveys and
material authoring from the project video, before assembling.
"""
import sys,os,subprocess,re,math
sys.dont_write_bytecode=True
from painter import *
from Studio.layers import state,floats
PARTS=['gate','page','portrait','sweeps','flecks','aura','type','rubbing','halo']
PIPELINE=['survey.py','lens.py','pigment.py','drawing.py','aperture.py',
    'trace_type.py','serifs.py','typecase.py','wind.py','sleet.py','rubbing.py','aura.py']
CONFIG=BASE/'layout_controls.json'
def label(obj):
    return re.sub(r'_[0-9]+$','',obj['name'])
def word(obj):
    return re.sub(r'^(burn|verse|chalk|halo)_','',label(obj))
def knobs():
    neutral=dict(dx=0.,dy=0.,scale=1.,alpha=1.,ccw=0.,pivot=[960.,540.])
    items=set()
    names=set()
    for section in PARTS:
        for row in initial(BASE/(section+'.json')):
            if section=='type':names.add(word(row))
            elif section in ('page','portrait','sweeps','flecks','rubbing'):items.add(label(row))
    defaults={'parts':{m:dict(neutral) for m in PARTS},
              'planes':{m:dict(neutral) for m in sorted(items)},
              'type':{m:dict(neutral) for m in sorted(names)}}
    if not CONFIG.exists():CONFIG.write_text(json.dumps(defaults,indent=2))
    current=json.loads(CONFIG.read_text())
    for section,values in defaults.items():
        for key,default in values.items():current.setdefault(section,{}).setdefault(key,default)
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
        rows=initial(BASE/(part+'.json'))
        print('%-22s %4d'%(part,len(rows)),flush=True)
        for item in rows:
            if item['name'] in ids:raise ValueError('duplicate name: '+item['name'])
            ids.add(item['name'])
            path=(ROOT/item['file']).resolve()
            if BASE not in path.parents or not path.is_file():raise ValueError(str(path))
            if 'study' in path.parts or 'camera' in path.parts:raise ValueError('survey requested as art')
            files.add(path)
            keys=offset(item['keys'],cfg['parts'].get(part))
            keys=offset(keys,cfg['planes'].get(label(item)))
            if part=='type':keys=offset(keys,cfg['type'].get(word(item)))
            if part=='halo':
                keys=offset(keys,cfg['planes'].get('dust_'+word(item)))
            item['keys']=keys=hold_poses(keys)
            assert START<=keys[0][0]<=keys[-1][0]<=END,item
            assert all(b[0]>a[0] for a,b in zip(keys,keys[1:])),item
            assert all(np.isfinite(k).all() and len(k)==6 and k[3]>0. and 0.<=k[4]<=1. for k in keys),item
            if item.get('front'):
                assert part=='type' and keys[0][0]>=2870 and keys[-1][0]<=2875
            elif part=='type':assert keys[0][0]>=2876
            all_rows.append(item)
        name_map[part]=len(rows)
    layers=sorted(all_rows,key=lambda r:r['z'])
    byframe={n:0 for n in range(START,END+1)}
    for row in layers:
        for n in range(row['keys'][0][0],row['keys'][-1][0]+1):
            byframe[n]+=1
    assert min(byframe.values())>3
    early=[row for row in layers if row.get('front')]
    assert early
    for n in range(2870,2876):
        assert len([r for r in early if r['keys'][0][0]<=n<=r['keys'][-1][0]])==4
    print('front labels',len(early),flush=True)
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
