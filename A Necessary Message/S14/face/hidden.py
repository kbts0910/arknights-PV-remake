"""Retouch the hidden areas of the alternate unlettered arrangement.

Reconstruct the unseen strands with tapered strokes, sampled pigments
and a few small continuations of the existing brush texture. This plate
is for relettering or inspection. The calibrated shot keeps the earlier
master under the original lettering to preserve the thin translucent edges.
"""
from contours import *
RESTORE=DRAWS/'unlettered'
RESTORE.mkdir(exist_ok=True)
class Brush:
    def __init__(self):
        self.canvas=P(original())
        luma=P(gray(original()))
        self.grain=np.clip(luma-blur(luma,1.52),-4.,4.)
        self.cover=np.zeros((H,W),np.float32)
    def coat(self,outline,pigment,alpha=.85,sigma=1.19):
        line=np.array(outline,np.float32)
        i,j,w,h=c.boundingRect(line)
        x=max(0,i-round(3.*sigma)-2);y=max(0,j-round(3.*sigma)-2)
        l=min(W,i+w+round(3.*sigma)+2);d=min(H,j+h+round(3.*sigma)+2)
        shape=(d-y,l-x)
        weight=blur(poly(shape,line-P([x,y])),sigma)*alpha
        clip=np.s_[y:d,x:l]
        if isinstance(pigment,tuple):
            # Borrow a patch offset from the same area of the painting.
            u,v=pigment
            panel=original()[y+v:d+v,x+u:l+u]
            pigment=P(panel)
        elif isinstance(pigment,str):
            pigment=P([int(pigment[k:k+2],16) for k in (4,2,0)])
        else:pigment=P(pigment)
        surface=self.canvas[clip]
        surface+=(pigment+self.grain[clip][:,:,None]*.45-surface)*weight[:,:,None]
        self.cover[clip]=np.maximum(self.cover[clip],weight)
    def draw(self,spine,pigment,alpha=.85,sigma=1.04):
        data=np.asarray(spine,np.float32)
        # Smooth curves with variable width and a dry, tapered end.
        tabs=[]
        for j in range(len(data)-1):
            l,a,b,r=[data[np.clip(i,0,len(data)-1)] for i in (j-1,j,j+1,j+2)]
            s=np.arange(18,dtype=np.float32)[:,None]/18.
            pts=2.*a+(b-l)*s+(2.*l-5.*a+4.*b-r)*(s*s)+(-l+3.*a-3.*b+r)*(s*s*s)
            tabs.append(pts*.5)
        q=np.vstack([*tabs,data[-1:]])
        p=q[:,:2]
        normal=np.gradient(p,axis=0)[:,::-1]*P([-1.,1.])
        wing=normal*q[:,2:]/(np.linalg.norm(normal,axis=1,keepdims=True)+.0001)
        self.coat(np.vstack([p+wing,(p-wing)[::-1]]),pigment,alpha,sigma)
def clean_master():
    pen=Brush()
    dab=pen.coat
    hair=pen.draw
    # Left pillar, the two slender tips crossing behind the T and O.
    dab([(252,233),(271,243),(328,273),(320,300),(288,268),(263,255)],'c98e51',.55,3.2)
    hair([(260,210,.4),(269,240,2.6),(306,274,3.5),(319,307,.4)],'f6c175',.76,1.83)
    hair([(283,256,.1),(311,284,4.2),(325,317,1.1)],'70402d',.64,1.8)
    hair([(317,218,.1),(318,252,2.5),(328,272,2.8),(327,309,.3)],'433737',.81,1.85)
    hair([(382,209,.7),(354,235,4.8),(327,263,3.6),(308,287,.2)],'262529',.84,1.48)
    hair([(401,208,.3),(370,225,1.2),(341,249,1.0),(331,274,.3)],'aa6940',.77,1.16)
    hair([(346,354,.3),(359,297,2.5),(377,260,8.7),(434,233,.5)],'28292a',.71,2.4)
    # Restore two lower blade-shaped highlights crossing the M and O.
    hair([(551,205,.8),(525,225,4.0),(481,251,5.5),(440,281,.3)],'b97848',.75,2.05)
    hair([(537,214,.2),(509,230,1.5),(475,248,1.8),(438,275,.2)],'ffcb75',.91,.90)
    hair([(559,230,.3),(523,245,3.2),(467,279,3.7),(444,300,.3)],'282328',.74,1.65)
    hair([(482,363,.2),(497,313,3.2),(521,264,.7)],'342929',.59,1.35)
    # The dark fringe falls in front of the triangular red shoulder.
    hair([(539,430,.4),(518,386,5.9),(527,334,4.8),(568,258,.2)],'222127',.64,1.62)
    hair([(625,193,.3),(582,282,5.2),(574,341,3.3),(585,396,.5)],'282832',.82,1.72)
    hair([(630,194,.3),(612,252,4.2),(604,329,5.9),(619,396,1.4)],'322930',.88,2.16)
    hair([(631,194,.2),(622,260,8.5),(623,312,3.3),(638,351,.1)],'95634a',.68,3.4)
    hair([(636,215,.4),(638,243,2.7),(643,287,3.4),(651,337,.3)],'221d23',.87,1.5)
    hair([(635,253,.3),(630,259,1.6),(624,322,.3)],'d98e55',.72,1.05)
    hair([(685,127,.2),(665,201,6.1),(668,266,5.4),(693,324,2.1),(730,381,.2)],'3c2828',.8,2.4)
    hair([(689,126,.1),(680,201,3.6),(684,244,6.1),(703,286,3.1),(746,326,.4)],'50352e',.75,2.1)
    hair([(711,210,.2),(730,272,7.2),(779,329,.1)],'ca824e',.65,2.3)
    hair([(719,220,.1),(733,263,1.6),(765,313,.3)],'ffcd7a',.89,1.24)
    hair([(738,241,.3),(756,278,2.9),(780,312,1.4),(807,337,.1)],'ffcc79',.86,1.4)
    hair([(746,238,.2),(764,265,2.6),(779,296,2.0),(793,306,.1)],'995136',.68,1.34)
    # Pale cheek directly below the left iris.
    dab([(809,287),(850,277),(899,274),(925,293),(935,336),(846,335),(818,323)],(24,59),.83,5.9)
    dab([(828,270),(895,273),(928,262),(929,302),(902,288),(831,301)],'ffdf9d',.33,3.7)
    hair([(832,262,.2),(850,270,1.8),(879,266,2.1),(904,250,.2)],'ac572e',.78,1.18)
    hair([(819,250,.1),(834,269,2.1),(858,277,.4)],'f3b063',.77,1.18)
    hair([(899,209,.2),(916,241,2.1),(943,270,2.6),(989,291,.3)],'bb6737',.6,1.42)
    hair([(888,176,.4),(908,216,1.4),(935,259,3.4),(969,283,.2)],'fed37f',.77,1.28)
    hair([(888,181,.3),(906,225,1.25),(927,253,.3)],'8b462d',.85,1.11)
    hair([(953,294,.2),(944,316,1.21),(933,333,.3)],'fff3d2',.67,1.16)
    # The wind lifts the right curls across the S and O of SONG.
    hair([(1392,188,.3),(1444,215,8.7),(1464,258,7.4),(1463,302,1.4),(1452,339,.3)],'d88a4f',.69,2.5)
    hair([(1394,193,.4),(1444,219,3.1),(1462,264,3.3),(1456,315,.4)],'ffc76c',.92,1.31)
    hair([(1423,224,.3),(1438,248,2.8),(1436,281,1.42),(1425,307,.3)],'99543a',.65,1.48)
    hair([(1365,254,.3),(1396,242,2.6),(1426,248,3.9),(1448,265,.4)],'ffcb7a',.67,1.72)
    hair([(1411,351,.2),(1435,307,2.3),(1451,279,.5)],'a6653d',.77,1.5)
    hair([(1474,288,.1),(1479,310,1.1),(1468,330,.3)],'e39559',.82,1.07)
    hair([(1519,374,.3),(1548,351,3.6),(1580,329,5.2),(1611,300,7.4),(1635,254,.4)],'6a4b38',.74,2.46)
    hair([(1510,377,.5),(1544,354,1.1),(1592,320,1.9),(1610,294,3.5),(1625,259,.2)],'d88a55',.87,1.37)
    hair([(1570,342,.4),(1595,322,1.1),(1606,307,.1)],'ffd07e',.78,1.03)
    uv=u8(pen.canvas)
    # Remove four tiny white remnants where the W and apostrophe meet
    # the outward lash. Retain the highlights belonging to the pupil.
    ink=np.zeros((H,W),'uint8')
    for x,y,r,b,k in [(893,234,903,218,3),(905,246,910,249,4),(935,247,940,244,4),(944,265,952,260,3),(954,237,959,253,10)]:
        c.line(ink,(x,y),(r,b),255,k,c.LINE_AA)
    patch=np.s_[191:291,866:997]
    uv[patch]=c.inpaint(uv[patch],ink[patch],3.8,c.INPAINT_NS)
    pen.canvas=P(uv)
    hair([(865,214,.1),(884,220,1.7),(899,229,1.7),(913,241,.2)],'4c3025',.82,1.04)
    hair([(937,230,.2),(951,248,1.46),(975,267,.2)],'ffcc79',.67,1.34)
    hair([(935,247,.2),(954,271,1.6),(998,292,.1)],'e29343',.57,1.38)
    uv=u8(pen.canvas)
    save(RESTORE/'Portrait.png',uv)
    save(RESTORE/'Repairs.png',u8(pen.cover*255.))
    save(F/'restored.jpg',np.vstack([original()[BAND],uv[BAND]]))
    return uv
def build_unlettered():
    raw=clean_master()
    ids=read(DRAWS/'masks.png')
    clear=shrink(P(ids==0),9)
    under=carry(raw,clear)
    drift=raw.copy()
    mask0=shrink(P(ids>0),1)>.5
    drift[mask0]=u8(under)[mask0]
    floor=save(RESTORE/'Surround.png',drift)
    eyes=spread(P(ids>=len(SKETCH)-1),2)
    skin=raw.copy()
    lid=shrink(P(ids>=len(SKETCH)-1),1)>.5
    skin[lid]=u8(carry(raw,1.-eyes))[lid]
    result=Stack(BASE,5300,5374,0,(1920,1080))
    result.still('Surround',floor,1.,5300,5374,0,262)
    for j,name in enumerate(SKETCH,1):
        a=edges(ids,j)
        if name=='Face':
            a=np.maximum(a,spread(P(ids>=len(SKETCH)-1),1))
        plate,x,y=clip(skin if name=='Face' else raw,blur(a,.45))
        loc=save(RESTORE/(name+'.png'),plate)
        result.still(name,loc,1.08+j*.085,5300,5374,x,262+y)
    result.dump('deck.json')
    sj=Scene([BASE/'deck.json'],origin=0,h=1080)
    proof=sj.render(5300)
    save(BASE/'review/Unlettered.jpg',proof)
    check=c.absdiff(proof[FRAME],raw)
    print('unlettered parts',len(result.layers),'reassembly',np.mean(check),np.max(check),flush=True)
if __name__=='__main__':build_unlettered()
