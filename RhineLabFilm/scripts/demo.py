"""Render one plate and the active subtitle into an isolated cache, then grade them."""
import argparse,os,sys,subprocess,shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'scripts/film'))
os.chdir(ROOT)
from grade import cue,shot_at,curve,OS_LEVEL
import cv2 as cv
def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--blender',default=os.environ.get('BLENDER_EXE','blender'))
    parser.add_argument('--master',type=Path,default=Path('Visit-Full.blend'))
    parser.add_argument('--cpu',action='store_true')
    opt=parser.parse_args()
    f=5305
    assert shot_at(f)==['bound'] and curve(f,*OS_LEVEL)==0
    if not opt.master.is_file():parser.error('Missing master')
    for key,frame in [('bound',f),('dialogue',cue[f][0])]:
        cmd=[opt.blender,'-b','--factory-startup','--disable-autoexec',str(opt.master),
             '--python-exit-code','1','-P','scripts/film/render.py','--',key,str(frame),
             '100','0','demo/film']
        if opt.cpu:cmd.append('--cpu')
        subprocess.run(cmd,check=True)
    # Isolate these plates from production caches.
    import lens,grade
    lens.PLATES=ROOT/'cache/demo/film'
    raw=lens.PLATES/'bound/5305.png'
    out=ROOT/'renders/demo'
    out.mkdir(parents=True,exist_ok=True)
    shutil.copyfile(raw,out/'5305-before.png')
    result=grade.combine(f)
    if result.shape!=(1080,1920,3) or not cv.imwrite(str(out/'5305-after.png'),result):
        raise RuntimeError('Cannot write demo')
    print('OK: renders/demo/5305-before.png, renders/demo/5305-after.png')
if __name__=='__main__':main()
