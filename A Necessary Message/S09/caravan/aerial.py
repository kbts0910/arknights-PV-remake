"""Calibrate the drifting light independently of the advancing party.
Fit one translucent wash to broad fields on a 16 × 7 rig. Each lamp
stores ink colour and opacity. Decorations and sharp occlusions have
no part in the fit. The artwork itself stays on the character cels.
"""
from rail import *
import csv
PX=16
METER=(1920//PX,816//PX)
NODES=(16,7)
HUE=BASE/'camera'/'daylight.csv'
def reduce(im):return c.resize(im,METER,interpolation=c.INTER_AREA)
def support(scene,n):
    mask=blank()
    for obj,pose in scene.byframe[n]:
        pic=textures.get(obj['file'])
        if pic.ndim!=3 or pic.shape[2]!=4:continue
        x,y,s,a,r=pose
        x,y=round(x),round(y+124)
        assert s==1. and r==0.
        h,w=pic.shape[:2]
        u,v=max(x,0),max(y,0)
        X,Y=min(1920,x+w),min(816,y+h)
        if u>=X or v>=Y:continue
        layer=pic[v-y:Y-y,u-x:X-x,3]
        field=mask[v:Y,u:X]
        np.maximum(field,layer,out=field)
    if n<3436:mask[:,:]=spread(mask,2)
    mask[:7,:]=255
    mask[-7:,:]=255
    return u8(255.*(mask<22))
def window(pic,valid,den):
    out=np.empty((METER[1],METER[0],3),np.float32)
    for channel in range(3):
        out[:,:,channel]=reduce(c.bitwise_and(pic[:,:,channel],valid))/den
    return out
def resize(pic,bounds):return c.resize(pic,bounds,interpolation=c.INTER_CUBIC)
def measure(pic,observed,support,n):
    w=P(reduce(support))/255.
    z=np.maximum(.016,w)
    plate=window(pic,support,z)
    vision=window(observed,support,z)
    delta=vision-plate
    sigma=5.1 if n<3485 else 4.65
    def mean(field):
        return blur(field*live[:,:,None],sigma)/den[:,:,None]
    live=unit((w-.025)/.32)
    for pass_index in range(3):
        den=np.maximum(.0001,blur(live,sigma))
        p=mean(plate)
        d=mean(delta)
        cov=(mean(delta*plate)-d*p).mean(2)
        var=(mean(plate*plate)-p*p).mean(2)
        strength=unit(-cov/(var+120.))
        residual=delta-d+(plate-p)*strength[:,:,None]
        err=np.mean(np.abs(residual),axis=2)
        live=unit((w-.06)/.56)*unit(10.5/np.maximum(.05,err))
    # Constrain each emitter to positive light and alpha. Soft colour
    # changes are kept out of the luminosity of the underlying cels.
    floor=np.maximum(d/np.maximum(20.,251.-p),-d/np.maximum(p-4.,23.))
    floor=unit(floor.max(2))
    alpha=np.maximum(strength,floor)
    alpha=np.minimum(alpha,.43 if n>=3485 else .33)
    alpha*=smooth((np.max(np.abs(d),axis=2)-1.)/3.8)
    alpha=blur(alpha,1.15)
    tint=np.clip((d+p*alpha[:,:,None]),0.,255.*alpha[:,:,None])
    rate=resize(alpha,NODES)
    toner=resize(tint,NODES)
    nodes=np.dstack((toner,rate*255.))
    nodes[nodes[:,:,3]<1.3]=0.
    return nodes
def survey(first=3400):
    from afterglow import Fire
    flame=Fire()
    cast=show(SEQUENCE,132,816)
    lines=show(['lace','thunder','onward'],132,816)
    textures.limit=132*2**20
    rows={}
    for n,frame in grab(range(first,END+1),crop=False):
        if n in HOLDS:continue
        visible=support(lines,n)
        field=cast.render(n)
        light=measure(field,frame[132:948],visible,n)
        rows[n]=light.copy()
        flame.project(n,frame[132:948],field,light)
        if n%5==0:print(n,'wash',round(float(light[:,:,3].mean()),2),round(float(light[:,:,3].max()),2),flush=True)
    flame.finish()
    return rows
def write(rows):
    with HUE.open('w',newline='',encoding='ascii') as out:
        wr=csv.writer(out)
        wr.writerow(['frame','lamp_x','lamp_y','blue','green','red','opacity'])
        for n,lamp in rows.items():
            for y in range(NODES[1]):
                for x in range(NODES[0]):
                    b,g,r,a=lamp[y,x]
                    if a<.1:values=[0.,0.,0.,0.]
                    else:values=[max(0.,min(255.,v*255./a)) for v in (b,g,r)]+[a/255.]
                    wr.writerow([n,x,y,*[round(float(k),6) for k in values]])
def read_wash():
    data=np.loadtxt(HUE,delimiter=',',skiprows=1)
    rows={}
    for n,x,y,b,g,r,a in data:
        if int(n) not in rows:rows[int(n)]=np.zeros((NODES[1],NODES[0],4),np.float32)
        rows[int(n)][int(y),int(x)]=P([b*a,g*a,r*a,255.*a])
    return rows
def make():
    rows=read_wash()
    board=Board()
    for n,nodes in rows.items():
        if not np.any(nodes):continue
        label=SEQUENCE[angle_i(n)]
        proj=resize(nodes,(480,204))
        proj=c.copyMakeBorder(proj,1,1,1,1,c.BORDER_REPLICATE)
        proj=straight(proj)
        keys=box(n,end_at(n),x=-2.5,y=129.5,a=1.,s=4.)
        board.put(f'glow_{label}_{n}',78,proj,keys,trim=False)
    board.marked('aerial')
    print('lamps',len(board.layers),flush=True)
if __name__=='__main__':
    if '--reuse' not in sys.argv:write(survey())
    make()
