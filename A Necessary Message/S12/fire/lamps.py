"""Backdrop exposure. The scene is lit by an independently adjustable
bank of low-frequency lamps. Meter only diffuse regions away from
the words and the edging. Each pose stores a 21 x 12 grid.
"""
from boards import *
import csv
from Studio.layers import textures
NODES=(21,12)
METER=(192,108)
HUE=TRACK/'lamps.csv'
def playback():
    textures.limit=116*2**20
    return show(['flash','turn','profile','iris','fortress','camp'])
def reduce(im):return c.resize(im,METER,interpolation=c.INTER_AREA)
def room(n):
    # Approximate support of kinetic type. Higher resolution masks and
    # the actual word breaks are defined in press.py and words.py.
    a=np.zeros((1080,1920),np.uint8)
    if n==4128:a[826:]=255
    elif 4129<=n<=4132:a[:]=255
    elif 4133<=n<=4136:a[206:853]=255
    elif 4137<=n<=4139:a[:916]=255
    elif 4140<=n<=4143:
        a[:318]=255
        a[352:643,739:1172]=255
    elif 4144<=n<=4160:a[:]=255
    elif 4161<=n<=4228:
        a[:325]=255
        a[734:]=255
        if n==4228:a[402:639,605:1069]=255
    elif 4229<=n<=4232:
        a[:658,129:1176]=255
        a[712:,:542]=255
    elif 4233<=n<=4251:a[:]=255
    elif 4252<=n<=4281:
        a[313:757]=255
        a[187:963,1217:]=255
        a[713:,:543]=255
    elif n==4282:
        a[590:,:543]=255
    elif 4283<=n<=4300:a[:]=255
    elif 4301<=n<=4327:a[481:,:1665]=255
    return a
def clean(obs,base,stage,n):
    b,g,r=c.split(obs)
    low=c.min(c.min(b,g),r)
    delta=c.subtract(low,c.min(c.min(base[:,:,0],base[:,:,1]),base[:,:,2]))
    sat=c.subtract(c.max(c.max(b,g),r),low)
    stage=stage.copy()
    stage[:,:219]=stage[:,1701:]=255
    reject=((low>155)&(sat<68))|(low>216)|((low>85)&(sat<44)&(delta>31))
    forbidden=spread(np.uint8(reject)*stage,4)
    if 4129<=n<=4132:
        forbidden[low>143]=255
    if 4144<=n<=4160 or 4233<=n<=4251 or 4283<=n<=4301:
        forbidden[(delta>25)&(sat<64)]=255
    if n==4327:
        forbidden[:660,630:1605]=255
    return 255-forbidden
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
    sigma=4.5 if 4129<=n<=4133 else 5.6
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
    limit=.72 if 4129<=n<=4133 else .40
    if n<=4128:limit=.16
    if 4225<=n<=4229:limit=.58
    alpha=np.minimum(alpha,limit)
    alpha*=smooth((np.max(np.abs(d),axis=2)-1.)/3.8)
    alpha=blur(alpha,1.15)
    tint=np.clip((d+p*alpha[:,:,None]),0.,255.*alpha[:,:,None])
    rate=resize(alpha,NODES)
    toner=resize(tint,NODES)
    nodes=np.dstack((toner,rate*255.))
    nodes[nodes[:,:,3]<1.3]=0.
    return nodes
def lamp(frame,base,n,space):
    field=measure(base,frame,clean(frame,base,space,n),n)
    return field
def apply(board,n,nodes,base):
    if not np.any(nodes):return base
    cloud=c.copyMakeBorder(resize(nodes,(480,270)),1,1,1,1,c.BORDER_REPLICATE)
    skin=straight(cloud)
    board.put(f'hearth_{scope(n)}_{n}',67,skin,box(n,end_at(n),-2.5,-2.5,1.,4.),trim=False)
    # Match the true scene renderer and Blender premultiplication rules.
    from Studio.layers import draw
    draw(base,skin,[-2.5,-258.5,4.,1.,0.],origin=0)
    return base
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
if __name__=='__main__':
    rows=read_wash()
    board=Board()
    for n,entry in rows.items():apply(board,n,entry,np.zeros((1080,1920,3),np.uint8))
    board.marked('warmth')
