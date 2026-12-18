"""Set the focus of the pale fire after the actors have been exposed.
The raised dots at an edge are alternately crisp and soft. Estimate white
pigment opacity only within the drawn stencil, except where type covers it.
A separate alpha channel is stored, never the content behind the flame.
"""
from painter import *
SIZE=488
SHADE=P([244.,247.,251.])
def old_shape(layer,x0):
    pic=read(ROOT/layer['file'])
    n,x,y=layer['keys'][0][:3]
    a=np.zeros((816,SIZE),np.float32)
    u,v=round(x)-x0,round(y)+124
    h,w=pic.shape[:2]
    a[v:v+h,u:u+w]=P(pic[:,:,3])/255.
    return a
def expected(field,light):
    q=c.resize(light,(field.shape[1],field.shape[0]),interpolation=c.INTER_CUBIC)
    return u8(P(field)*(1.-unit(q[:,:,3:]/255.))+np.maximum(0.,q[:,:,:3]))
def ink_matte(reference,base,alpha,n,side):
    target=SHADE[None,None,:]-P(base)
    seen=P(reference)-P(base)
    energy=np.sum(target*target,axis=2)/3.
    fresh=unit(np.sum(target*seen,axis=2)/np.maximum(18.,3.*energy))
    remainder=seen-target*fresh[:,:,None]
    fail=np.sqrt(np.sum(remainder*remainder,axis=2)/3.)
    local=smooth((blur(alpha,4.)-.008)/.066)
    inner=smooth((blur(alpha,2.3)-.015)/.11)
    limit=unit(.45*local+.65*inner)
    radius=smooth((blur(alpha,7.)-.005)/.037)
    trust=smooth((np.sqrt(energy)-20.)/74.)*smooth((33.-fail)/22.)
    trust*=.94*radius
    if n<3485:
        trust[364:439]=0.
        if 3453<=n<=3484:trust[239:555]*=.63
    if side and n>=3485:trust[648:767,:113]=0.
    # In soft areas carry the observed focus beyond the inner line.
    corona=unit(blur(fresh,3.)/.19)
    support=unit(.42*limit+.65*radius*corona)
    value=unit(fresh*1.016)*support
    return unit(alpha+(value-alpha)*trust)
class Fire:
    def __init__(self):
        self.board=Board()
        self.stamps={}
        for obj in initial(BASE/'lace.json'):
            if obj['name'].startswith('lace_') and obj['keys'][0][0]<3548:
                _,side,stamp=obj['name'].split('_')
                self.stamps[int(stamp),side]=obj
            else:self.board.layers.append(obj)
    def project(self,n,original,painting,lamps):
        if n<3436 or n>=3548:return
        model=expected(painting,lamps)
        for i,side in enumerate(('l','r')):
            label=self.stamps[n,side]
            x0=0 if i==0 else 1920-SIZE
            project=old_shape(label,x0)
            under=model[:,x0:x0+SIZE]
            ref=original[:,x0:x0+SIZE]
            alpha=ink_matte(ref,under,project,n,i)
            frame=encode(SHADE,alpha)
            unique=self.board.unique('flame_'+side,91,n,frame,x0,132)
            assert unique
            self.board.layers[-1]['name']=label['name']
    def finish(self):
        assert len(self.board.layers)==len(initial(BASE/'lace.json'))
        self.board.marked('lace_live')
