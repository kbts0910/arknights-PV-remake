"""Correct the heat of the gauntlet and continue the finest luminous
edge of the hair over two previous small masked holes. Register only
the local patches of paint observed without the type on top.
"""
from cels import *
def field_lens(tag,n):return optics('iris',n) if tag=='iris' else lens(n)
def project(tag,rect,ids):
    x0,y0,x1,y1=rect
    h,w=y1-y0,x1-x0
    x,y=coords(h,w)
    x+=x0
    y+=y0
    acc=np.zeros((h,w,3),np.float32)
    total=np.zeros((h,w),np.float32)
    for n,p in grab(ids,crop=False):
        M=field_lens(tag,n)@mat(x0,y0)
        loc=points(M,np.stack((x-x0,y-y0),axis=2))
        u,v=loc[:,:,0],loc[:,:,1]
        a,b,l,r,f=ids[n]
        weight=f*smooth((v-a)/9.)*smooth((b-v)/9.)
        weight*=smooth((u-l)/11.)*smooth((r-u)/11.)
        pic=c.remap(p,loc,None,c.INTER_CUBIC)
        acc+=P(pic)*weight[:,:,None]
        total+=weight
    return u8(acc/np.maximum(.0001,total[:,:,None])),total
def band(board,tag,piece,z,x0,y0,pic,alpha,control):
    ink=encode(pic,alpha)
    keys=[]
    for n in range(min(control),max(control)+1):
        T=field_lens(tag,n)@mat(x0,y0)
        s,x,y=values(T)
        a=nmap(surface_at(n),control)
        keys.append([n,x,y,s,a,0.])
    board.put(tag+'_'+piece+'_finish',z,ink,keys)
def light(board):
    rect=(2991,1028,3271,1510)
    donors={4211:(238,787,204,1749,.32),4212:(238,787,204,1749,.6),
        4213:(238,792,204,1749,.81),4214:(238,791,204,1749,1.),4215:(251,791,204,1749,1.05),
        4216:(251,791,204,1749,1.05),4217:(251,791,204,1749,.82),
        4218:(251,791,204,1749,.37)}
    pic,total=project('iris',rect,donors)
    x,y=coords(*total.shape)
    strand=np.interp(y,[0,144,225,300,390,470],[170,154,145,131,110,51])
    alpha=smooth(P((97.-np.abs(x-strand))/46.))*smooth((y-12.)/62.)*smooth((456.-y)/58.)
    alpha*=smooth((total-.052)/.47)
    # In the lower section every exposure is crossed by tiny lettering.
    # Continue two neighbouring profiles along the curvature of the lock.
    source=inspect('iris')
    def axis(t):return 3152.-.095*(t-1200.)-.00045*(t-1200.)**2
    v=P(y+rect[1])
    u=P(x+rect[0]-axis(v))
    above=c.remap(source,P(u+axis(1321.)),P(1321.+0.*v),c.INTER_CUBIC)
    below=c.remap(source,P(u+axis(1489.)),P(1489.+0.*v),c.INTER_CUBIC)
    t=smooth((v-1316.)/170.)
    blend=c.blendLinear(above,below,1.-t,t)
    mix=smooth((v-1281.)/53.)*smooth((1509.-v)/41.)
    mix*=smooth((76.-abs(u))/30.)
    alpha=unit((1.-mix)*alpha+mix)
    weight=mix/np.maximum(.00001,alpha)
    pic=c.blendLinear(pic,blend,1.-weight,weight)
    band(board,'iris','sunline',32,*rect[:2],pic,alpha,
         {4210:.0,4212:.63,4214:.97,4217:.99,4219:.59,4221:.0})
def cheeks(board):
    rect=(2080,1243,2582,1430)
    donors={4213:(286,791,202,1736,.36),4214:(240,790,209,1738,.77),
      4215:(266,790,209,1735,1.),4216:(244,790,202,1735,1.),4217:(256,791,202,1735,.58)}
    pic,total=project('iris',rect,donors)
    x,y=coords(*total.shape)
    alpha=smooth((y-12.)/41.)*smooth((184.-y)/35.)*smooth((x-15.)/76.)*smooth((476.-x)/71.)
    alpha*=smooth((total-.04)/.54)
    band(board,'iris','lowerLash',31,*rect[:2],pic,alpha,
         {4210:.0,4212:.35,4214:.94,4217:.94,4219:.26,4220:.0})
def hand(board):
    rect=(762,906,1098,1214)
    donors={4301:(915,1077,736,1067,.85),4302:(937,1077,736,1067,.92),
      4303:(943,1077,736,1067,1.),4304:(963,1077,736,1067,1.),
      4307:(981,1077,736,1067,.93),4310:(993,1077,743,1041,.85),
      4314:(994,1077,735,1055,.79),4318:(1008,1077,735,1055,.91),
      4320:(1016,1077,735,1055,.89),4323:(1031,1077,738,1055,.77),
      4325:(1041,1077,740,1064,.65),4326:(1054,1077,740,1064,.49)}
    pic,total=project('camp',rect,donors)
    piece=[(778,1063),(859,994),(880,968),(957,930),(1023,971),(1047,1015),
           (1003,1098),(960,1194),(798,1162)]
    shape=poly(total.shape,P(piece)-P(rect[:2]))
    alpha=blur(shape,7.1)*smooth((total-.02)/.48)
    # The independently drawn soft tungsten edge from the warmer lens
    # is kept at the outer limits.
    band(board,'camp','gauntlet',49,*rect[:2],pic,alpha,{4282:.99,4327:.99})
if __name__=='__main__':
    board=Board()
    hand(board)
    cheeks(board)
    light(board)
    board.marked('details')
