"""Optically exposed cel animation. Multiplicative controls for shutter,
independent position tracks and tint. Transparent colour is extended
underneath each occlusion to allow repositioning in the editor.
"""
from retouch import inspect
from shutter import *
from paths import paths
SETUP={
 'blade':[(4122,4128,0)],
 'turn':[(4129,4129,4129),(4130,4130,4130),(4131,4131,4131),(4132,4132,4132),
         (4133,4133,4133),(4134,4134,4134),(4135,4136,4135),(4137,4139,4138),
         (4140,4144,4142),(4145,4184,0)],
 'profile':[(4185,4195,0),(4196,4209,0)],
 'iris':[(4210,4210,4210),(4211,4211,4211),(4212,4213,4213),(4214,4218,0),(4219,4220,4220),
         (4221,4221,4221),(4222,4222,4222),(4223,4224,4223),(4225,4225,4225),
         (4226,4226,4226),(4227,4227,4227),(4228,4228,4228)],
 'fortress':[(4229,4229,4229),(4230,4230,4230),(4231,4231,4231),(4232,4234,4233),
        (4235,4244,0),(4245,4246,4246),(4247,4249,4248),(4250,4250,4250),
        (4251,4251,4251),(4252,4252,4252),(4253,4253,4253),(4254,4254,4254),
        (4255,4256,4255),(4257,4259,4258),(4260,4264,4260),(4265,4279,0),(4280,4281,4281)],
 'camp':[(4282,4327,0)]}
GAIN={}
FINE={4210:(-4.1,11.2),4223:(7.2,3.4),4225:(22.9,10.5),4226:(46.4,13.1),4227:(85.5,6.85),4228:(283.,63.5),
 4229:(-64.,-4.),4230:(-6.9,-.4),4231:(-4.3,-.6),4248:(-.6,-2.3),4251:(-3.9,5.3),4252:(1.2,23.8),4253:(0.,-6.8),4254:(0.,-3.2)}
SHIFT={}
TINT={}
SPARE=122
@lru_cache(maxsize=1)
def survey():
    return {int(row[0]):row for row in np.loadtxt(TRACK/'shutter.csv',delimiter=',')}
def shock(tag,key):
    if not key:return np.zeros((3,3),np.float64)
    v=survey()[key]
    k=float(v[1])
    k={4131:.42,4132:.85,4135:.50,4210:.75,4225:.51,4226:.52,4227:.51,
        4228:.70,4229:1.21,4251:.48,4252:.68,4253:.36}.get(key,k)
    M=offset(tag,key)*k*GAIN.get(key,1.)
    if 4256<=key<=4264:
        centre=D([1050.,780.])
        M[:2,2]+=centre*M[0,0]
        M[0,0]=M[1,1]=0.
    return M
def bounds(tag,a,b,key):
    w,h=dims(tag)
    margin=SPARE+int(norm(shock(tag,key),(w,h))*.5)
    if not key:margin=74
    A=D([[-margin,-margin],[1920+margin,1080+margin]])
    points_all=np.concatenate([points(np.linalg.inv(optics(tag,n)),A) for n in range(a,b+1)])
    left,top=np.maximum([0,0],np.floor(points_all.min(0))).astype(int)
    right,bottom=np.minimum([w,h],np.ceil(points_all.max(0))).astype(int)
    return left,top,right,bottom
def place(tag,name,n,xy):
    X=mat(*FINE.get(surface_at(n),(0.,0.)))@optics(tag,n)@mat(*xy)
    track=SHIFT.get((tag,name))
    if track:X=X@mat(*timed(track,n))
    s,x,y=values(X)
    return [n,x,y,s,1.,0.]
def cut(src,mask,fence):
    # A low-resolution paint extension gives the next cel its own backing.
    # Keep the two-pixel antialiasing margin out of this fill operation.
    blocked=shrink(fence,3)
    if blocked.any():
        h,w=mask.shape
        size=(max(3,w//6),max(3,h//6))
        visible=np.minimum(255.,P(255-blocked))*P(mask)/65025.
        m=c.resize(visible,size,interpolation=c.INTER_AREA)
        if m.max()>.3:
            down=np.zeros((size[1],size[0],3),np.float32)
            for j in range(3):
                down[:,:,j]=c.resize(src[:,:,j]*visible,size,interpolation=c.INTER_AREA)/np.maximum(.001,m)
            base=u8(carry(down,unit(m*1.2)))
            under=c.resize(base,(w,h),interpolation=c.INTER_CUBIC)
            src=src.copy()
            region=blocked>252
            src[region]=under[region]
    a=blur(spread(mask,1),.61)
    return np.dstack((src,a))
def pieces(tag):
    src=inspect(tag)
    w,h=dims(tag)
    occupied=np.zeros((h,w),np.uint8)
    layers=[('skin' if tag=='iris' else 'sky',None),*paths(tag).items()]
    spare=SPARE+(104 if tag=='iris' else 0)
    for z,(name,path) in reversed(list(enumerate(layers,2))):
        a=np.zeros((h,w),np.uint8)
        if path is None:a[:]=255
        else:c.fillPoly(a,[np.int32(np.rint(path))],255,lineType=c.LINE_AA)
        x,y,ww,hh=c.boundingRect(a)
        if ww<3 or hh<3:continue
        if path is not None and c.countNonZero(c.subtract(a,occupied))<23:continue
        x0,x1=max(0,x-spare),min(w,x+ww+spare)
        y0,y1=max(0,y-spare),min(h,y+hh+spare)
        crop=np.s_[y0:y1,x0:x1]
        img=cut(src[crop],a[crop],occupied[crop])
        color=TINT.get((tag,name))
        if color:img[:,:,:3]=u8(P(img[:,:,:3])*P(color))
        yield name,z,img,x0,y0
        np.maximum(occupied,a,out=occupied)
def expose(pic,motion,xy):

    if not np.any(motion):return pic
    # Warp the premultiplied colour, then unassociate for Blender.
    dx,dy=xy
    M=mat(-dx,-dy)@motion@mat(dx,dy)
    data=pic.copy()
    for channel in range(3):
        data[:,:,channel]=c.multiply(data[:,:,channel],data[:,:,3],scale=1./255.)
    out=shutter(data,M,1.)
    valid=out[:,:,3]>1
    for channel in range(3):
        chan=c.divide(out[:,:,channel],out[:,:,3],scale=255.)
        chan[~valid]=0
        out[:,:,channel]=chan
    return out
def run(tag):
    board=Board()
    w,h=dims(tag)
    poses=SETUP[tag]
    zones={a:bounds(tag,a,b,key) for a,b,key in poses}
    for name,z,pic,x0,y0 in pieces(tag):
        count=0
        for a,b,key in poses:
            left,top,right,bottom=zones[a]
            u,v=max(x0,left),max(y0,top)
            r,s=min(x0+pic.shape[1],right),min(y0+pic.shape[0],bottom)
            if u>=r or v>=s:continue
            sample=pic[v-y0:s-y0,u-x0:r-x0]
            if not np.any(sample[:,:,3]):continue
            image=expose(sample,shock(tag,key),(u,v))
            xx,yy,ww,hh=c.boundingRect(image[:,:,3])
            if ww*hh<16:continue
            l,t=max(0,xx-2),max(0,yy-2)
            du,dv=u+l,v+t
            img=image[t:yy+hh+2,l:xx+ww+2]
            if a==4228 and du==0:
                img=c.copyMakeBorder(img,0,0,278,0,c.BORDER_REPLICATE)
                du-=278
            keys=[place(tag,name,n,(du,dv)) for n in range(a,b+1)]
            name_tag=('near' if a==4185 else 'breach' if a==4235 else tag)
            stem=f'{name_tag}_{name}_'+(str(key) if key else 'still')
            if img[:,:,3].min()==255:board.put(stem,z,img[:,:,:3],keys,trim=False,kind='jpg')
            else:board.put(stem,z,img,keys,trim=False)
            count+=1
        print(tag,name,count,flush=True)
    board.marked(tag)
    print(tag,len(board.layers),'layers',flush=True)
if __name__=='__main__':
    for tag in (sys.argv[1:] or ['blade','profile','iris','turn','fortress','camp']):run(tag)
