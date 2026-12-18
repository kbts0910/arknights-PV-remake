"""Rebuild, render and inspect the feature locally. Never invokes the Blender UI."""
import os, argparse, sys, json, subprocess, re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
os.chdir(ROOT)
sys.path.insert(0,str(ROOT/'scripts/film'))
from timeline import CUTS, DURATION, strips, ids, ranges
from encode import FILM

DEFAULT=os.environ.get('BLENDER_EXE','blender')
MASTER='Visit-Full.blend'
LOG=ROOT/'cache/film-log'
FRAMES='108,330,900,1000,1130,1386,1491,1612,2100,2700,3201,4001,4666,5196,5230,5294,5331,5400,5464,5943,6117,6200,6537,6707,6828,6985,7118,7144,7200,7336,7517,7668,7900'
HUD='673-727,741,746,751,764-776,820-834,847,857-868,893-903,926,937-944,953,971,990'

def local(script,*args):
    subprocess.run([sys.executable,'-u','scripts/'+script+'.py',*args],check=True)

def remaining(script,args,log):
    # Recover only from device loss during a camera render. In particular
    # never trust a later PNG left on disk by a previous version of a shot.
    if script not in ('film/render','render'):return
    if not re.search(r'Illegal address in|CUDA (?:error|queue)|OptiX error|device lost',log,re.I):return
    opt=list(args)
    camera=script=='film/render'
    slot=1 if camera else 2
    spec=opt[slot]
    queue=list(ids(opt[0]) if spec=='cues' else ranges(spec))
    pattern=r'^FRAME [^ ]+ (\d+) ' if camera else r'^SHOT (\d+) '
    done=set(map(int,re.findall(pattern,log,re.M)))
    if not queue:return
    later=[f for f in queue if f not in done]
    # Recheck the last frame as well, even if the interruption happened on exit.
    first=queue.index(later[0]) if later else len(queue)-1
    opt[slot]=','.join(str(f) for f in queue[max(0,first-1):])
    return opt

def blender(opt,tag,script,*args,file=None,attempt=0):
    cmd=[opt.blender,'-b','--factory-startup']
    if file:cmd.append(file)
    cmd+=['--python-exit-code','1','-P','scripts/'+script+'.py','--',*args]
    suffix='' if not attempt else f'-retry{attempt}'
    log=LOG/f'{tag}{suffix}.txt'
    print('Blender',tag,'>',log.relative_to(ROOT),flush=True)
    with log.open('wb') as fp:
        rc=subprocess.run(cmd,stdout=fp,stderr=subprocess.STDOUT).returncode
    if rc:
        report=log.read_text('utf8',errors='replace')
        retry=remaining(script,args,report) if attempt<2 else None
        if retry:
            print('Restarting interrupted GPU render',tag,'from frame',retry[1 if script=='film/render' else 2].split(',')[0])
            return blender(opt,tag,script,*retry,file=file,attempt=attempt+1)
        print('\n'.join(report.splitlines()[-28:]))
        raise SystemExit(rc)

def build(opt):
    for script in ['audio','prepare','film/faces','film/marks','film/audio_track']:
        local(script)
    # The pilot is built separately so Visit.blend and all manual edits
    # to that file stay intact. Sources include authored still textures.
    # Reuse the same physical assembly on both sides of the cut.
    blender(opt,'reels-build','film/build','reels')
    blender(opt,'visit-build','build','--segment')
    for key in CUTS:
        if key not in ('visit','reels'):blender(opt,key+'-build','film/build',key)
    blender(opt,'master','film/assemble','--segment')

def render(opt,keys):
    for key in keys:
        if key=='visit':
            cues=','.join(str(a) for a,_,_ in json.loads(Path('assets/captions.json').read_text('utf8')))
            for name,n,frames in [('captions','96',cues),('shot','36','169-672'),
                                  ('stage','24','673-1024'),('hud','48',HUD)]:
                blender(opt,name+'-film','render',name,n,frames,'100',
                        'resume' if opt.resume else 'replace',file=opt.master)
        else:
            names=[key] if key!='transfer' else [key,'transfer_clean','transfer_type']
            for name in names:
                blender(opt,name+'-film','film/render',name,'cues','100','0','film',
                        'resume' if opt.resume else 'replace',file=opt.master)

def affected(keys):
    # Multiple clips may contribute to a single block at a dissolve.
    return [k for k,(a,z) in FILM.items()
            if any(q<z and end>=a for key in keys for q,end in strips(key))]

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    g=ap.add_mutually_exclusive_group()
    g.add_argument('--build-only',action='store_true',help='Recreate Visit-Full.blend from scripts and stop')
    g.add_argument('--rebuild',action='store_true',help='Replace Visit-Full.blend from scripts and render')
    g.add_argument('--render-only',action='store_true',help='Render the edited master, then finish and verify (default)')
    g.add_argument('--finish-only',action='store_true',help='Grade current Blender plates and mux')
    g.add_argument('--review-only',action='store_true',help='Check the saved Blender master and both MP4s')
    g.add_argument('--audit-only',action='store_true',help='Check just the saved Blender master')
    ap.add_argument('--shots',help='Render only these comma-separated scenes, using existing output elsewhere')
    ap.add_argument('--blocks',help='Only re-encode these comma-separated blocks with --finish-only')
    ap.add_argument('--resume',action='store_true',help='Reuse Blender plates ONLY after an interrupted identical render')
    ap.add_argument('--no-review',action='store_true',help='Skip MP4 verification and comparisons')
    ap.add_argument('--silent',action='store_true',help='Export Visit-Silent.mp4 without the source or audio checks')
    ap.add_argument('--stills-only',action='store_true',help='Produce review images and skip comparison video')
    ap.add_argument('--audit',nargs='?',const=FRAMES,help='Also render F12 at these source frames (comma separated, inclusive ranges)')
    ap.add_argument('--list',action='store_true',help='List shot keys and corresponding encoding blocks')
    ap.add_argument('--blender',default=DEFAULT)
    ap.add_argument('--master',default=MASTER,help='Use an alternate saved master for rendering or audit')
    opt=ap.parse_args()
    if opt.list:
        if hasattr(sys.stdout,'reconfigure'):sys.stdout.reconfigure(errors='replace')
        for key,(a,z,name) in CUTS.items():print(f'{a:04d}–{z:04d}  {key:13} {name:34}  {",".join(affected([key]))}')
        return
    if opt.silent:
        if opt.rebuild or opt.build_only or opt.review_only:
            ap.error('--silent uses the existing study master and skips source review')
        opt.no_review=True
    if opt.master!=MASTER and (opt.build_only or opt.rebuild):
        ap.error('--master cannot redirect a rebuild. Use a separate project copy.')
    if not (opt.audit_only or opt.silent or opt.build_only or opt.review_only):
        if not Path('reference/source.mp4').is_file() and not Path('assets/film/original.m4a').is_file():
            ap.error('Missing reference/source.mp4. For the study master use --render-only --silent.')
    if opt.blocks and not opt.finish_only:ap.error('Use --blocks with --finish-only')
    if opt.shots and (opt.finish_only or opt.audit_only or opt.review_only or opt.build_only or opt.rebuild):
        ap.error('Use --shots when rendering from the saved master')
    keys=opt.shots.split(',') if opt.shots else list(CUTS)
    if set(keys)-set(CUTS):ap.error(f'Unknown shot. Choose from {", ".join(CUTS)}')
    blocks=opt.blocks.split(',') if opt.blocks else affected(keys)
    if set(blocks)-set(FILM):ap.error(f'Unknown block. Choose from {", ".join(FILM)}')
    LOG.mkdir(exist_ok=True,parents=True)
    if opt.build_only or opt.rebuild:build(opt)
    if not Path(opt.master).is_file():ap.error('Missing '+opt.master+'. Use --rebuild to create it.')
    if opt.audit or opt.audit_only or opt.build_only or opt.review_only or opt.rebuild:
        blender(opt,'audit','film/audit',*([opt.audit] if opt.audit else []),file=opt.master)
    if opt.audit_only or opt.build_only:return
    if not opt.review_only:
        if not opt.finish_only:render(opt,keys)
        from continuity import PROFILE,check_plates
        glass=[k for k in keys if k in PROFILE and k in blocks]
        if glass:
            status=check_plates(glass)
            (LOG/'plates.json').write_text(json.dumps(status,indent=2),'utf8')
            attention={k:list(v['over_64px']) for k,v in status.items() if v['over_64px']}
            if attention:
                print('Check unlit areas on the display',attention,flush=True)
                if opt.rebuild:raise SystemExit('Inspect cache/film-log/plates.json before encoding rebuilt plates')
        local('film/encode','--blocks',','.join(blocks),*(['--silent'] if opt.silent else []))
    if not opt.no_review:
        local('film/verify')
        local('film/compare',*(['--stills-only'] if opt.stills_only else []))
if __name__=='__main__':main()
