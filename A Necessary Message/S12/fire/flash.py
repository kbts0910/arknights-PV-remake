"""Local colour timing, sliding from yellow-white to orange-vermillion
over the weapon and glove. Calibrate a small field of colour matrices
from diffuse light away from the moving border. Apply it in each cel's
own coordinate system, under a soft independently controlled amber wash.
"""
from boards import *
from filigree import stencils,WIDTH
from Studio.layers import textures,state
NODES=(27,16)
TILE=(240,135)
def small(frame):return c.resize(frame,TILE,interpolation=c.INTER_AREA)
def sample_matrix(pic):
    b,g,r=c.split(P(pic)/255.)
    y=.16*b+.54*g+.30*r
    return [np.ones_like(y),b,g,r,np.maximum(0.,y-.29),np.maximum(0.,y-.58),np.maximum(0.,y-.79)]
def overcast(n):
    strength={4122:.36,4123:.23,4124:.16,4125:.16,4126:.13}[n]
    tone={4122:[217.,251.,251.],4123:[47.,240.,249.],4124:[29.,194.,252.],
       4125:[29.,194.,252.],4126:[68.,141.,251.]}[n]
    x,y=coords(136,242)
    u=(x-109.-4.*(n-4123))/124.
    v=(y-61.+(n-4123)*4.)/65.
    solar=np.exp(-(.48*(u+.31*v)**2+.68*v*v))
    return P(tone),strength*solar
def fit(n,source,under,clean):
    terms=sample_matrix(small(under))
    target=P(small(source))
    tone,beam=overcast(n)
    a=c.resize(beam,TILE)[:,:,None]
    target=(target-a*tone)/(1.-a)
    keep=unit((P(small(clean))-.31)/.61)
    keep*=unit((249.-target[:,:,0])/11.)*.33+.67
    h,w=NODES[::-1]
    count=len(terms)
    out=np.zeros((h,w,count,3),np.float64)
    for lap in range(2):
        def window(p):
            return c.resize(blur(keep*p,6.75),NODES,interpolation=c.INTER_LINEAR)
        lhs=np.zeros((h,w,count,count),np.float64)
        for j in range(count):
            for k in range(j,count):
                lhs[:,:,j,k]=lhs[:,:,k,j]=window(terms[j]*terms[k])
            for channel in range(3):out[:,:,j,channel]=window(terms[j]*target[:,:,channel])
        slope=np.diag([.000018,.00018,.00008,.00015,.00018,.000093,.000081])
        solution=P(np.linalg.solve(lhs+slope,out))
        pred=np.zeros_like(target)
        for j in range(count):pred+=c.resize(solution[:,:,j],TILE,interpolation=c.INTER_CUBIC)*terms[j][:,:,None]
        err=np.mean(np.abs(target-pred),axis=2)
        keep*=unit(19./np.maximum(.1,err))
    print(n,'basis',round(float(np.mean(err)),2),round(float(np.mean(err*keep)/keep.mean()),2),flush=True)
    return solution
def cleanliness():
    stains=stencils()
    matte=np.ones((1080,1920),np.float32)
    for i,alpha in enumerate(stains):
        active=smooth((blur(alpha,4.)-.004)/.074)
        side=matte[:,:WIDTH] if not i else matte[:,::-1][:,:WIDTH]
        side[:]=1.-active
    return matte
def measure():
    shade=show(['blade'])
    usable=cleanliness()
    textures.limit=93*2**20
    for n,frame in grab(range(4122,4127),crop=False):
        probe=shade.render(n)
        gain=fit(n,frame,probe,usable)
        np.save(TRACK/f'flash_{n}.npy',gain)
def develop(pic,gain,x,y):
    h,w=pic.shape[:2]
    z=pic[:,:,:3]
    target=np.empty_like(z)
    for t in range(0,h,216):
        band=z[t:t+216]
        hh=band.shape[0]
        terms=sample_matrix(band)
        M=mat(-x,-y-t)@mat(-.5,-.5)@np.diag([1920/NODES[0],1080/NODES[1],1.])@mat(.5,.5)
        value=np.zeros_like(band,dtype=np.float32)
        for j,part in enumerate(terms):
            if not np.any(part):continue
            W=c.warpAffine(gain[:,:,j],M[:2],(w,hh),flags=c.INTER_CUBIC,borderMode=c.BORDER_REPLICATE)
            value+=W*part[:,:,None]
        target[t:t+hh]=u8(np.minimum(value,P([247,249,251])))
    if pic.shape[2]==4:
        target[pic[:,:,3]==0]=0
        return np.dstack((target,pic[:,:,3]))
    return target
def whiteout(board):
    solid=np.empty((56,98,3),np.uint8)
    solid[:]=[244,249,249]
    board.put('whiteout',2,solid,box(4118,4121,-9,-9,1.,20.))
    x,y=coords(59,82)
    for i in (0,1):
        for j in (0,1):
            shadow=np.exp(-((x/27.)**2+(y/17.)**2))
            if j:shadow=shadow[::-1]
            if i:shadow=shadow[:,::-1]
            col=[104,217,243]
            strength=(.032 if i else .045)*(1.21 if j else 1.)
            tile=encode(col,shadow*strength)
            keys=box(4118,4121,x=1920-164 if i else 0,y=1080-118 if j else 0,s=2.)
            board.put(f'warm_corner_{i}_{j}',3,tile,keys,trim=False)
def expose():
    source=initial(BASE/'blade.json')
    board=Board()
    whiteout(board)
    for item in source:
        row=item.copy()
        row['keys']=row['keys'][-2:]
        board.layers.append(row)
    for n in range(4122,4127):
        gain=np.load(TRACK/f'flash_{n}.npy')
        for obj in source:
            name=obj['name'].removesuffix('_still')
            pic=read(ROOT/obj['file'])
            x,y,s,a,r=state(obj['keys'],n)
            y+=256.
            assert abs(s-1.)<1e-5 and r==0.
            h,w=pic.shape[:2]
            x0,y0=max(0,int(-x-33)),max(0,int(-y-33))
            x1,y1=min(w,int(1953.-x)),min(h,int(1113.-y))
            if x0>=x1 or y0>=y1:continue
            img=pic[y0:y1,x0:x1]
            if img.shape[2]==4 and not img[:,:,3].any():continue
            ink=develop(img,gain,x+x0,y+y0)
            kind='png' if ink.shape[2]==4 else 'jpg'
            board.unique(name,obj['z'],n,ink,x+x0,y+y0,kind=kind)
        tone,beam=overcast(n)
        board.put('solar_'+str(n),56,encode(tone,beam),box(n,n,-5,-5,1.,8.),trim=False)
        print(n,'painted',flush=True)
    board.marked('flash')
if __name__=='__main__':
    if '--reuse' not in sys.argv:measure()
    expose()
