"""Project the editable portrait and lens plates into the cinematic gate.
Source material is used only during calibration and proof, not in this file.
The full shot and a compact unlit arrangement can be edited independently."""
from contours import *
from lightplates import project_lights
from emboss import painting_fields
from adjust import open_gaps,release
from press import SCRIBE
CONTROL=BASE/'controls.json'
ANIM=BASE/'keys.json'
FONT=(('Tomo',145,555),('Rro',555,815),('Ws',815,1125),('Song',1338,1788))
class Folio(Stack):
    def __init__(self):
        super().__init__(BASE,LO,HI,0,(1920,1080))
        self.ctrl={}
        self.animated={}
        self.parts=set()
        if CONTROL.is_file():self.ctrl=json.loads(CONTROL.read_text(encoding='utf-8-sig'))
        if ANIM.is_file():self.animated=json.loads(ANIM.read_text(encoding='utf-8-sig'))
    def params(self,key,n):
        # A relative local adjustment can be superimposed on camera motion.
        opts=self.ctrl.get(key,[0.,0.,1.,1.])
        frames=self.animated.get(key,[])
        if not frames:return opts
        a,b,k,w=opts
        u,v,z,q=state(frames,n) or [0.,0.,1.,1.]
        return a+u,b+v,k*z,w*q
    def note(self,key,z,n,im,x,y,scale=1.,finish=None):
        self.parts.add(key)
        name=f'{key}_{n}'
        dest=A/key/(name+'.png')
        save(dest,im)
        stop=end(n) if finish is None else finish
        poses=[]
        for frame in sorted({n,stop}):
            a,b,k,w=self.params(key,frame)
            px=(x-960.)*k+960.+a
            py=(y-540.)*k+540.+b
            poses.append([frame,px,py,scale*k,w,0.])
        self.track(name,dest,z,poses,part=key)
    def controls(self):
        values={name:self.ctrl.get(name,[0.,0.,1.,1.]) for name in sorted(self.parts)}
        CONTROL.write_text(json.dumps(values,ensure_ascii=False,indent=1),encoding='utf8')
        if not ANIM.is_file():ANIM.write_text('{}',encoding='utf8')
def blackout(folio):
    panel=np.full((820,W,3),8,'uint8')
    panel[0]=9
    panel[2]=7
    panel[-4:]=6
    folio.note('Pause',1.,5297,panel,0,130,finish=5299)
@lru_cache(1)
def painting():
    return read(DRAWS/'masks.png'),read(DRAWS/'Quiet.png'),read(DRAWS/'Skin.png')
def project(n,camera,parameters):
    clear,eye,face=painting()
    bare,mesh,beam,grade=painting_fields(n,camera)
    sample=grid(*D)+zoom(mesh,D)
    def expose(pic,mode=c.INTER_LINEAR):
        return c.remap(pic,sample,None,mode,borderMode=c.BORDER_REPLICATE)
    labels=expose(clear,c.INTER_NEAREST)
    bare=open_gaps(bare,n,mesh,camera,FONT,parameters)
    pic,lights=project_lights(n,bare,(beam,grade))
    pic=release(n,pic,bare,lights,parameters)
    mask0=shrink(P(labels!=0),1)>.5
    back=pic.copy()
    bg=expose(eye)
    back[mask0]=bg[mask0]
    # Keep underpainting only in the socket area. The iris plates finish
    # at the rim of the eyelid, covering the entire soft extension.
    covered=shrink(P(labels>=len(SKETCH)-1),1)>.5
    under=expose(face)
    facepaint=pic.copy()
    facepaint[covered]=under[covered]
    return labels,back,pic,facepaint,lights
def individual(labels,j,name,pic,skin):
    ids=labels==j
    colour=pic
    if name=='Face':
        colour=skin
        ids|=labels>=len(SKETCH)-1
    x,y,w,h=c.boundingRect(np.uint8(ids))
    if not w or not h:return None
    left=max(0,x-4);top=max(0,y-4)
    roi=np.s_[top:y+h+4,left:x+w+4]
    edge=blur(spread(P(ids[roi]),1),.43)
    plate=encode(colour[roi],edge)
    return plate,left,top
def project_paint(folio,n,cam):
    labels,back,pic,facepaint,lights=project(n,cam,folio.params)
    folio.note('Ground',1.,n,back,0,262)
    for j,key in enumerate(SKETCH,1):
        part=individual(labels,j,key,pic,facepaint)
        if part is None:continue
        im,x,y=part
        folio.note(key,1.08+j*.085,n,im,x,262+y)
    for key,j,im,x,y,s in lights:
        folio.note(key,3.+j*.07,n,im,x,262+y,s)
def project_letters(folio,n):
    with np.load(SCRIBE/f'{n}.npz') as point:
        ink=point['ink']
        a=P(point['stamp'])/255.
    bx,by,_,_=BBOX
    for j,(key,x0,x1) in enumerate(FONT):
        cut=clip(ink,a[:,x0-bx:x1-bx])
        if cut is None:continue
        im,x,y=cut
        folio.note(key,4.1+j*.04,n,im,x0+x,262+by+y)
def project_frame(folio,n,camera):
    for j,(key,k) in enumerate([('Upper','top'),('Lower','bottom')]):
        plate=camera[k]
        h=plate.shape[0]
        y0=(130,818)[j] if n<5318 else (254,816)[j]
        if n>=5318 and j==1:
            # Additional dark rim suppresses emission outside the field.
            plate=c.copyMakeBorder(plate,0,10,0,0,c.BORDER_CONSTANT,value=(0,0,0))
        panel=c.resize(plate,(W,plate.shape[0]),interpolation=c.INTER_CUBIC)
        folio.note(key,6.+.1*j,n,panel,0,y0)
def deck():
    from hidden import build_unlettered
    build_unlettered()
def full(ids=None):
    folio=Folio()
    if ids is None:deck()
    if ids is None or min(ids)<5300:blackout(folio)
    dates=seq() if ids is None else [n for n in ids if n>=5300 and n not in HOLDS]
    t=time.monotonic()
    for j,n in enumerate(dates):
        with getcam(n) as cam:
            project_paint(folio,n,cam)
            project_letters(folio,n)
            project_frame(folio,n,cam)
        if j%4==0 or n==dates[-1]:
            print(j,n,len(folio.layers),'elapsed',round(time.monotonic()-t,1),flush=True)
    if ids is None:folio.controls()
    folio.dump('layers.json' if ids is None else 'draft.json')
if __name__=='__main__':full([int(n) for n in sys.argv[1:]] or None)
