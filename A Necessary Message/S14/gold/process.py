"""Project the individual paper pieces through the refracting field and
move the camera. Rebuilding a shot only needs art, contour mattes and
camera readings. The montage itself never asks for a film frame."""
from cut import *
import time
from Studio.layers import draw,over,textures
CONTROL=BASE/'controls.json'
PIVOT=(960.,540.)
RUBRIC={
'hold': [('LeftHold',0,342),('Hold',342,703),('Fast',703,956),('RightHold',956,1368)],
'peace':[('LeftPeace',0,347),('Peace',347,938),('RightPeace',938,1368)],
'sing': [('LeftSing',0,373),('Will',373,673),('Sing',673,967),('RightSing',967,1368)]}
class Paper(Board):
    def __init__(self):
        super().__init__()
        self.ed={}
        if CONTROL.exists():self.ed=json.loads(CONTROL.read_text(encoding='utf8'))
        self.refs=set()
    def expose(self,key,z,n,im,x,y,scale=1.,opacity=1.,cut=False):
        if cut:
            l,t,w,h=c.boundingRect(im[:,:,3].copy())
            if w<=0:return
            i=max(0,l-2);j=max(0,t-2)
            im=im[j:t+h+2,i:l+w+2]
            x+=i*scale;y+=j*scale
        name=key+'_'+str(n)
        self.refs.add(key)
        u,v,s,p=self.ed.get(key,[0.,0.,1.,1.])
        w,h=PIVOT
        x=(x-w)*s+w+u;y=(y-h)*s+h+v
        keys=box(n,end_at(n),x,y,p*opacity,s*scale)
        target=ART/key/(name+'.png')
        save(target,im)
        self.track(name,target,z,keys,part=key)
    def controls(self):
        f={k:self.ed.get(k,[0.,0.,1.,1.]) for k in sorted(self.refs)}
        CONTROL.write_text(json.dumps(f,indent=1,ensure_ascii=False),encoding='utf8')
@lru_cache(1)
def cutmasks():
    labels=read(CUTS/'matte.png')
    sky=read(CUTS/'Aureole.png')
    return labels,sky
@lru_cache(1)
def falls():return np.load(TRACK/'horizons.npz')['trace']
def sample(n):return np.load(CAL/f'{surface_at(n)}.npz')
def geometry(n,camera):
    m=P(camera['uv'])
    b=P(camera['soft'])
    xy=grid(*SHAPE)+zoom(m,SHAPE)+P([0.,top(n)])
    bright=artwork()
    labels,cloud=cutmasks()
    target=c.remap(labels,xy,None,c.INTER_NEAREST,borderMode=c.BORDER_REPLICATE)
    # Direct undistorted light that will shine through the foreground paper.
    full=c.remap(bright,xy,None,c.INTER_CUBIC,borderMode=c.BORDER_REPLICATE)
    sky=c.remap(cloud,xy,None,c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
    return foggy(full,b),sky,target,b
def light(n,full,sky,shade):
    # Separate the pigment response from the light reflected in the lens.
    # The diffuse paper responds to the local exposure before the wide halo.
    alpha_lobe=.33
    cold=zoom(shade,SHAPE)
    base=u8(P(full)+(1.-alpha_lobe)*cold)
    back=u8(P(sky)+(1.-alpha_lobe)*cold)
    # Lens tint solved on a sparse lattice to prevent detail transfer.
    a=P(subsample(base,GRADE))
    d=shade*alpha_lobe
    glow=np.maximum(d/np.maximum(8.,255.-a),-d/np.maximum(a,8.)).max(2)
    glow=np.clip(glow*1.13+.006,0.,.80)
    tint=a+d/np.maximum(.005,glow[:,:,None])
    alpha=unit(zoom(glow,(480,139)))
    mist=np.clip(zoom(tint,(480,139)),0.,255.)
    edge=np.dstack([u8(mist),u8(255.*alpha)])
    return base,back,c.copyMakeBorder(edge,1,1,1,1,c.BORDER_REPLICATE)
def layer_plate(board,n,camera):
    full,sky,labels,soft=geometry(n,camera)
    art,bg,halo=light(n,full,sky,P(camera['shade']))
    front=P(labels!=0)
    # Keep antialias fringes under the corresponding cut-out. Each ink
    # edge ends with a feathered transparency over the underpainting.
    front=c.erode(front,np.ones((3,3),'uint8'))
    back=art.copy()
    back[front>.5]=bg[front>.5]
    board.expose('Amber',1.,n,back,0,TOP)
    for j,name in enumerate(PATHS,1):
        hit=np.uint8(labels==j)
        x,y,w,h=c.boundingRect(hit)
        if not h:continue
        i=max(0,x-4);k=max(0,y-4)
        roi=np.s_[k:y+h+4,i:x+w+4]
        cov=spread(P(hit[roi]),1)
        a=unit(blur(cov,.46))
        plate=np.dstack([art[roi],u8(a*255.)]).copy()
        plate[plate[:,:,3]==0]=0
        board.expose(name,1.1+j*.08,n,plate,i,TOP+k)
    board.expose('Backlight',2.4,n,halo,-5.5,TOP-5.5,4.)
def lettering(board,n,camera):
    fitted=TRACK/'type'/f'{n}.npz'
    if fitted.exists():
        with np.load(fitted) as table:
            a=table['stamp'];ink=table['ink']
    else:
        a=camera['letters'];ink=camera['colour']
    label=title(n)
    for j,(name,l,r) in enumerate(RUBRIC[label]):
        alpha=a[:,l:r]
        v=np.empty((a.shape[0],r-l,4),np.uint8)
        v[:,:,:3]=u8(ink)
        v[:,:,3]=alpha
        board.expose(name,3.+j*.05,n,v,286+l,TOP+193,cut=True)
def matte(board,n,camera):
    r=falls()[n-(START-1)]
    for j,(name,start,key) in enumerate([('North',130,'upper'),('South',818,'lower')]):
        # Smooth lateral spill, but preserve narrow two-pixel transition
        # from the photographic gate into the picture.
        v=camera[key]
        x=c.resize(v,(120,132),interpolation=c.INTER_CUBIC)
        p=r[start:start+132]
        x=u8(P(x)-x.mean(1)[:,None,:]+p[:,None,:])
        if j==0:
            x[-1]=u8(.5*P(x[-1])+.5*p[-1][None,:])
        else:
            x[0]=u8(.5*P(x[0])+.5*p[0][None,:])
        board.expose(name,6.+j*.1,n,c.resize(x,(WIDTH,132),interpolation=c.INTER_LINEAR),0,start)
def artwork_still():
    # A second, compact edit without the travelling glass. Camera keys
    # are explicit, so changing the advance does not require remeasuring.
    board=Board()
    labels,sky=cutmasks()
    keys=[at(n) for n in range(START,END+1)]
    board.track('Aureole',CUTS/'Aureole.png',1.,keys)
    raw=artwork()
    for j,label in enumerate(PATHS,1):
        a=blur(spread(P(labels==j),1),.56)
        pic=np.dstack((raw,u8(255.*a)))
        pic[pic[:,:,3]<1]=0
        x,y,w,h=c.boundingRect(pic[:,:,3].copy())
        path=save(CUTS/(label+'.png'),pic[y:y+h,x:x+w])
        board.track(label,path,1.1+j*.08,[at(n,x,y) for n in range(START,END+1)])
    for j,start in enumerate((0,BOTTOM)):
        f=save(CUTS/f'Black_{j}.png',np.zeros((TOP,1920,3),'uint8'))
        board.hold('Gate_'+str(j),7.+j*.1,f,START,END,0,start)
    board.marked('deck')
def through(board,n):
    with sample(n) as camera:
        layer_plate(board,n,camera)
        lettering(board,n,camera)
        matte(board,n,camera)
def run(ids=None):
    b=Paper()
    if ids is None:artwork_still()
    all_frames=distinct() if ids is None else ids
    t=time.perf_counter()
    for j,n in enumerate(all_frames):
        if n in HOLDS:continue
        through(b,n)
        if j%10==0 or j==len(all_frames)-1:
            print(j,n,len(b.layers),round(time.perf_counter()-t,1),flush=True)
    if ids is None:
        b.controls();b.dump()
    else:b.marked('draft')
def reprint():
    b=Paper()
    keys={k[0] for line in RUBRIC.values() for k in line}
    b.layers=[a for a in initial(BASE/'layers.json') if a.get('part') not in keys]
    for n in distinct():
        with sample(n) as camera:lettering(b,n,camera)
    b.layers.sort(key=lambda a:(a['keys'][0][0],a['z']))
    b.dump()
    print('Refitted',len(b.layers),flush=True)
if __name__=='__main__':
    if 'reprint' in sys.argv:reprint()
    else:
        selected=[int(n) for n in sys.argv[1:]]
        run(selected or None)
