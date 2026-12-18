"""Bezier tracery over the aerial view. Coordinates refer to a 1.21×
drawing of the right-hand filigree. Both sides share the same centre line,
with independent grain and depth of field.
"""
from board import *
F=1.21
X0,Y0=1250,132
P=np.float32
PATH=[(98,252),
(130,244,190,259,213,240),(238,212,235,185,297,170),
(322,164,370,174,373,153),(374,131,339,106,306,122),
(323,95,393,106,407,147),(414,167,435,192,461,192),
(519,190,550,175,566,146),(581,124,564,90,593,71),
(571,113,602,119,643,114),(669,111,672,92,666,50),
(682,91,686,123,656,128),(636,133,591,124,588,158),
(585,185,613,177,626,155),(637,135,663,134,706,129),
(752,124,780,139,808,174),(757,128,724,146,687,158),
(666,165,663,182,688,179),(719,174,743,186,734,225),
(730,163,686,215,631,193),(596,183,579,199,583,221),
(566,198,540,204,516,205),(485,206,504,236,539,240),
(572,247,598,238,615,228),(600,270,519,266,492,238),
(446,192,382,167,320,203),(283,225,278,238,291,258),
(263,244,200,260,220,283),(246,307,323,296,321,258),
(322,242,313,233,308,232),(359,236,417,275,424,323),
(413,358,467,379,496,350),(478,394,425,377,399,338),
(379,310,379,269,340,281),(301,296,342,334,343,370),
(341,376,338,373,338,366),(310,278,203,344,180,299),
(156,252,128,268,98,252)]
def graphic(seed=351,hard=False):
    p=[P(PATH[0])]
    t=np.linspace(0.,1.,31,dtype='float32')[:,None]
    for x0,y0,x1,y1,x2,y2 in PATH[1:]:
        b=t
        a=1.-b
        pts=a**3*p[-1]+3.*a*a*b*P([x0,y0])+3.*a*b*b*P([x1,y1])+b**3*P([x2,y2])
        p.extend(pts[1:])
    shape=(355,685)
    mask=poly(np.asarray(shape)*2,P(p)*2./F)
    mask=c.resize(mask,(shape[1],shape[0]),interpolation=c.INTER_AREA)
    y,x=np.indices(shape,np.float32)
    intensity=unit((y-.301*x+126.)/231.)
    pigment=field(seed,shape)*.27
    inside=unit(.08+.99*intensity**1.52+pigment*unit(1.2-intensity*1.51))
    area=mask*inside
    ridge=mask-shrink(mask,1)
    alpha=unit(area+ridge*.47)
    if hard:return alpha
    color=np.dstack([199.+43.*intensity,216.+29.*intensity,206.+47.*intensity])
    return encode(color,alpha)
def project(im,mat,factor):
    return c.warpAffine(im,mat[:2],(int(round(im.shape[1]*factor)),int(round(im.shape[0]*factor))),
                     flags=c.INTER_LINEAR,borderMode=c.BORDER_CONSTANT)
def solve():
    alpha=graphic(hard=True)
    template=alpha[168:328,70:428]
    rows=[]
    for n,f in grab(range(2016,2077),crop=False):
        right=f[132:740,1150:,0].astype(np.float32)
        left=f[132:740,:770,0][:,::-1].astype(np.float32)
        q=.69*right+.31*left
        p=unit((q-84.)/156.)
        shot=c.resize(p,None,fx=.45,fy=.45,interpolation=c.INTER_AREA)
        if n<=2038:
            angles=range(-21,23,3)
            scales=(.92,1.,1.08)
        else:
            angles=range(-6,8,2)
            scales=(.985,1.,1.015)
        best=(-1.,0,0,0,0)
        for a in angles:
            for scale in scales:
                M=c.getRotationMatrix2D((179.,80.),a,scale)
                M*=.45
                w=c.warpAffine(template,M,(161,72))
                r=c.matchTemplate(shot,w,c.TM_CCOEFF_NORMED)
                _,score,_,(u,v)=c.minMaxLoc(r)
                if score>best[0]:best=(score,(u+.5)/.45+1150+179.,(v+.5)/.45+132+80.,a,scale)
        rows.append([n,*best])
        if n%4==0 or n<2025:print(n,[round(r,3) for r in best],flush=True)
    np.savetxt(BASE/'study'/'ribbon.csv',np.asarray(rows),delimiter=',',fmt='%.5f')

PINS={2016:(1486,465,-12.),2017:(1493,428,-7.),
      2018:(1496,411,-4.),2020:(1499,401,-3.),
      2023:(1499,394,-1.8),2026:(1500,391,-1.2),
      2031:(1500,387,-.75),2036:(1499,383,-.38),2042:(1499,380,-.1),
      2050:(1499,380,0.),2060:(1499,379,.1),2067:(1499,380,.25),
      2072:(1491,378,1.1),2076:(1477,374,2.4)}
def ribbon_camera(n,mirrored):
    x,y,a=hermite(PINS,n)
    # Place the centre at the lower curl of the design.
    m=c.getRotationMatrix2D((249.,248.),float(a),1.)
    m[:,2]+=np.array([x-249.-1120.,y-248.-132.])
    if mirrored:m[0]=np.array([0.,0.,799.])-m[0]
    return np.float32(m)
def animate():
    deck=Board()
    sources=[premul(graphic(j)) for j in (513,804)]
    for n,f in grab(range(2016,2077),crop=False):
        if n in HOLDS:continue
        for side,label in enumerate(('right','left')):
            x0=0 if side else 1120
            source=sources[side]
            roi=f[132:626,x0:x0+800]
            mat=ribbon_camera(n,side)
            shape=c.warpAffine(source,mat,(800,494),flags=c.INTER_LINEAR)
            channel=roi[:,:,1].astype(np.float32)/255.
            reference=shape[:,:,3]/255.
            # The focus pool travels over the white and stippled segments.
            gain0=abs(channel-blur(channel,2.15))
            gain1=abs(reference-blur(reference,2.15))
            weight=blur(gain1,2.5)
            amount=blur(gain0*weight,9.)/np.maximum(.00008,blur(gain1*weight,9.))
            sharp=smooth((amount-.105)/.54)
            sharp=blur(sharp,6.5)
            ys,xs=np.indices(reference.shape,np.float32)
            feel=.5+.5*np.sin(n*.098-xs*.016+ys*.023+side*1.77)
            t=unit(.921*sharp+.13*feel)
            if n>=2069:t=unit(t+(.72*t+.36)*smooth((n-2068.)/7.))
            soft=blur(shape,4.4)
            out=straight(soft+(shape-soft)*t[:,:,None])
            # Vary wash opacity on the inner stroke: the crest sharpens at
            # the end of the move while its throat stays translucent.
            gate=1.-.24*smooth((224.-ys)/85.)*smooth((xs-400.)/92.) if side else 1.-.24*smooth((224.-ys)/85.)*smooth((400.-xs)/92.)
            if n<2020:gate*=.93
            out[:,:,3]=u8(gate*out[:,:,3])
            deck.unique('ribbon_'+label,142,n,out,x0,132)
    deck.marked('ribbon')
if __name__=='__main__':
    if '--measure' in sys.argv:solve()
    else:animate()
