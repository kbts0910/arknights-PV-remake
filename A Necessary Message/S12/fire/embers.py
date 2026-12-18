"""Procedural glints, driven by their own paths over the battlements."""
from lenses import *
from cels import FINE
GOLD=P([222.,230.,238.])
GLOW={
 4230:[1096.,170.],4231:[1172.6,176.8],4232:[1219.5,186.],4233:[1252.3,191.4],
 4234:[1274.4,196.1],4235:[1293.8,201.9],4236:[1310.1,207.],4241:[1354.6,250.3],
 4242:[1361.6,263.2],4243:[1366.1,276.7],4247:[1380.,357.],4248:[1382.,389.],
 4250:[1387.,454.9],4251:[1391.,524.8],4252:[1411.,709.],4253:[1429.,869.],
 4254:[1433.,938.6],4255:[1437.8,982.3],4256:[1439.3,1016.3],4257:[1438.3,1042.],
 4258:[1444.,1063.],4259:[1444.5,1082.],4260:[1443.,1098.]}
FIRST={4254:[440,465],4255:[443,505],4258:[446,587],4260:[452,620],4263:[452,657],
 4265:[455,674],4269:[460,697],4275:[468,713],4278:[481,719],4280:[495,717],4281:[509,713]}
def glow_position(n):return timed(GLOW,surface_at(n))
def bead():
    v,u=np.indices((128,192),np.float32)
    x=u-96.
    y=v-64.
    theta=.19
    dx=(x*np.cos(theta)-y*np.sin(theta))/42.
    dy=(x*np.sin(theta)+y*np.cos(theta))/27.
    core=smooth((1.03-dx*dx-dy*dy)/.28)
    core*=smooth((25.-.13*x-y)/4.)
    return P(core)
def streak(brush,n):
    width={4230:50,4231:26,4232:18,4233:13,4234:10,4235:8,4236:7}.get(n,0)
    height={4247:16,4248:19,4250:29,4251:51,4252:112,4253:56,4254:33,
            4255:22,4256:18,4257:15,4258:12,4259:12,4260:11}.get(n,0)
    if not width and not height:return blur(brush,1.75)
    return blur(c.blur(brush,(max(1,width|1),max(1,height|1))),2.)
def run():
    board=Board()
    master=bead()
    for n in range(4230,4261):
        if n in HOLDS:continue
        x,y=glow_position(n)
        a=streak(master,n)
        pic=encode(GOLD,a)
        board.unique('daybreak',73,n,pic,x-96.,y-64.)
    for i,(w,h,angle,sigma) in enumerate(((11,7,-46.,1.95),(10,7,-37.,1.7),(6,4,-31.,1.2))):
        dot=np.zeros((50,50),np.uint8)
        c.ellipse(dot,(25,25),(w,h),angle,0,360,255,-1,lineType=c.LINE_AA)
        brush=blur(P(dot)/255.,sigma)
        keys=[]
        for n in range(4254,4282):
            loc=timed(FIRST,surface_at(n))
            scale=float(lens(n)[0,0]/lens(4256)[0,0])
            delta=P([(0,0),(108,-52),(358,56)][i])*scale
            x,y=loc+delta
            opacity=nmap(n,{4254:.41,4258:.84,4261:.98,4279:.97,4281:.88})
            length=nmap(n,{4254:21.,4256:14.,4259:5.,4262:1.,4281:1.})
            if length>1.1:
                a=c.blur(brush,(1,int(round(length))|1))
                board.unique(f'glint_{i+1}',72,n,encode(GOLD,a),x-25.,y-25.,opacity)
            else:
                keys.append([n,x-25.*scale,y-25.*scale,scale,opacity,0.])
        board.put(f'glint_{i+1}_still',72,encode(GOLD,brush),keys,trim=False)
    board.marked('embers')
if __name__=='__main__':run()
