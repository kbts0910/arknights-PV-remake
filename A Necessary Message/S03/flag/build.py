"""Gather authored tracks and regenerate all artwork when requested."""
from board import *
import subprocess
import argparse
from Studio.layers import state

def combine():
    layers=[]
    for name in ('atmosphere','cloth','type'):
        part=initial(BASE/(name+'.json'))
        layers.extend(part)
    # Four held exposures in the film. Earlier and later keys preserve
    # interpolation elsewhere, including the pigment and type trajectories.
    for part in layers:
        path=part['keys']
        if len(path)<2:continue
        for hold in HOLDS:
            if not path[0][0]<hold<=path[-1][0]:continue
            left=state(path,hold-1)
            right=state(path,hold)
            if left is None or right is None or left==right:continue
            after=state(path,hold+1)
            rows={k[0]:k for k in path}
            rows[hold-1]=[hold-1]+left
            rows[hold]=[hold]+left
            if after is not None:rows[hold+1]=[hold+1]+after
            path=[rows[k] for k in sorted(rows)]
        part['keys']=path
    layers.sort(key=lambda o:(o['z'],o['keys'][0][0],o['name']))
    count=set()
    expected=set(range(START,END+1))
    files=set()
    for obj in layers:
        assert obj['name'] not in count,obj['name']
        count.add(obj['name'])
        asset=ROOT/obj['file']
        assert asset.is_file(),str(asset)
        files.add(asset.resolve())
        keys=obj['keys']
        assert START<=keys[0][0]<=keys[-1][0]<=END,obj['name']
        assert all(a[0]<b[0] for a,b in zip(keys,keys[1:])),obj['name']
        for key in keys:
            assert len(key)==6 and key[3]>0. and 0.<=key[4]<=1.,key
        expected.difference_update(range(keys[0][0],keys[-1][0]+1))
    assert not expected,expected
    target=BASE/'layers.json'
    tmp=BASE/'layers.tmp'
    tmp.write_text(json.dumps(dict(layers=layers),ensure_ascii=False,allow_nan=False),encoding='utf8')
    tmp.replace(target)
    print('Registered',len(layers),'tracks with',len(files),'artworks taking',
          round(sum(t.stat().st_size for t in files)/1e6,1),'MB',flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--rebuild',action='store_true',help='Regenerate all materials from local studies.')
    parser.add_argument('--animate',action='store_true',help='Animate with the current wind controls.')
    params=parser.parse_args()
    command=lambda name,*args:subprocess.run([sys.executable,str(BASE/(name+'.py')),*args],check=True)
    if params.rebuild:
        command('type_art')
        command('atmosphere')
        command('surface')
    elif params.animate:
        command('surface','--animate')
    combine()
