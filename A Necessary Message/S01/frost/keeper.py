"""Footfall exposure sheet for the uphill reverse angle (25 fps).
Locations are on a 254x270 tracing field around the advancing shoulder.
The two boot identities exchange depth at the crossing, not at the cut.
"""
from .step import *
from S01.flash import UP
# Measured ends of the heel strokes. A value with no visible heel is a
# prediction for rigging. Never make a hidden leg visible to fill a gap.
EXTREMA=[
(112,228,154,217),(127,225,153,215),(136,215,151,213),
(126,213,166,209),(118,216,167,210),(116,216,166,210),(114,211,161,209),
(120,208,154,205),(137,213,148,211),(138,214,158,207),
(132,216,169,208),(121,216,165,206),(118,217,163,208),(121,214,152,208),
(135,214,150,206),(139,210,152,207),(136,204,163,193),
(127,207,170,201),(119,211,163,204),(119,208,165,201),
(121,205,158,203),(136,210,154,203),(144,204,159,200),
(136,208,164,200),(127,207,168,202),(125,206,166,201),(126,204,164,201),
(128,215,153,203),(144,204,155,202),(139,207,162,201),
(128,201,170,195),(120,207,171,200),(120,205,168,196),(125,204,159,197),
(136,202,151,201),(141,202,155,194),(138,196,164,193),
(128,202,169,194),(120,207,164,197),(118,202,155,198),(129,205,147,194)]
CROSS=[232,250,269,291,313,335]
# Upper brush passes, not painted on the coat. Ellipse centre and extent.
DRY={231:(98,122,62,34),234:(148,99,44,36),237:(117,108,51,52),240:(143,91,33,34),243:(109,134,59,54),246:(80,158,58,41),252:(111,131,50,32),256:(130,144,27,47),259:(173,154,27,48),262:(115,128,55,45),268:(124,99,49,39),271:(159,156,32,34),274:(175,124,57,75),277:(101,156,39,44),284:(148,145,62,65),287:(112,99,39,44),290:(144,146,74,72),294:(140,154,59,46),296:(136,115,39,63),299:(130,105,41,25),302:(89,147,44,45),306:(115,128,43,44),309:(158,111,42,36),312:(108,135,49,33),315:(110,144,85,69),319:(146,125,48,62),321:(106,125,52,45),324:(167,147,43,33),327:(135,145,39,36),331:(156,101,45,39),334:(164,134,29,36),337:(105,154,47,32),340:(122,125,62,33),343:(151,172,58,37),346:(104,143,49,47)}
y,x=np.indices((270,254),dtype='float32')
def clipped(q):return np.minimum(1.,np.maximum(0.,q))
def lens(cx,cy,w,h,r=.22):
 return clipped((1.10-np.hypot((x-cx)/w,(y-cy)/h))/r)
def track(st,t,end,label,rgba,z,origin,pivot):
 # The stroke can be rotated around its joint in Blender. Preserve a
 # separate screen anchor even through the almost transparent exposures.
 bx,by,bw,bh=c.boundingRect(u8(rgba[:,:,3]>2))
 if not bw or not bh:return
 l=max(0,bx-2);k=max(0,by-2)
 im=rgba[k:by+bh+2,l:bx+bw+2].copy()
 im[im[:,:,3]<=1]=0
 st.still(f'B11_{label}_{t}',im,z,t,end-1,origin[0]+l,origin[1]+k,hinge=[float(pivot[0]-l),float(pivot[1]-k)],phase=t)
def pose(st,i,t,end,loc):
 pic=read(U/f'body_{t}.png')
 paper=np.interp(t,[224,227,231,237,283,318,349],[248,238,227,224,224,223,222.5])
 white=UP[t-217] if t<=235 else 0.
 tone=pic[:,:,1].astype('float32')
 tone=unit((tone-255.*white)/(255.*(1-white)))*255.
 paper=(paper-255.*white)/(1-white)
 ink=clipped((paper-tone-4.)/19.)
 fiber=np.random.default_rng(966772+t).standard_normal(tone.shape,dtype='float32')
 tone=tone*.922+c.GaussianBlur(tone,(3,3),.76)*.078+fiber*.44
 # The mantle and the boot tips lose their silhouettes into moving snow.
 # Keep independent pigment only on pressure above a dry-brush threshold.
 length=(t-224.)/125.
 lo,yy,hi,yh=EXTREMA[i]
 coat=lens(134,137,76,84-8*length,.21)
 ties=lens(82,143,51,43,.26)
 hood=lens(145,103,36,44,.26)
 heelL=lens(lo,yy-4,22,20,.3)
 heelR=lens(hi,yh-5,21,17,.3)
 stray=lens(192,178,25,31,.46)
 main=np.maximum.reduce([coat,ties,hood,heelL,heelR,stray])
 fl=DRY.get(t)
 if fl:main=np.maximum(main,lens(*fl)*.9)
 if t==349:main*=clipped((y-59.)/33.)*clipped((200.-x)/45.)
 edge=clipped((np.minimum(x,253-x)-4.)/15.)*clipped((248.-y)/16.)
 strength=main*ink*edge
 k=np.maximum(1.,np.minimum(58.,tone*.52))
 deposit=clipped((paper-tone)/np.maximum(1.,paper-k))
 # Paint the articulated pieces on one cool palette. A little more tooth
 # at the cuffs, very little pigment in the flying lower edge of the coat.
 colour=value(tone,fiber*.15)
 true=unit((paper+(colour-paper)/np.maximum(.001,deposit[:,:,None]))/255.)*255.
 sheet=deposit*strength
 low=clipped((y-yy+27.)/19.)
 ground=lens(144,213,78,32,.32)*low
 limit=clipped((y-yy+28.)/16.)
 heelL*=limit;heelR*=limit
 if t>=299:
  # Avoid adding opaques under a bright fleck or thickening the heel.
  sheet*=1.-.048*ground
 rem=sheet
 def expose(label,z,mask0,joint):
  nonlocal rem
  a=unit(rem*mask0)
  rem=unit((rem-a)/np.maximum(.00001,1.-a))
  track(st,t,end,label,u8(np.dstack((true,255.*a))),z,loc,joint)
 # Foreground wind crosses the head on its own exposure. Segment only the
 # bristles; the dark mass of the hood is not connected to this drawing.
 if fl:
  high=np.abs(tone-c.GaussianBlur(tone,(13,13),3.7))
  edgeweight=.14+.76*unit(high/62.)
  expose('Scumble',14.51,lens(*fl)*edgeweight,(fl[0],fl[1]))
 near=sum(a<=t for a in CROSS)%2
 centre=((lo+hi)*.5,(yh+yy)*.5)
 take=clipped(.5+(centre[0]-x)*.24)
 expose(('Left' if near else 'Right')+'Step',13.62,heelL*take,(lo,yy-7))
 expose(('Right' if near else 'Left')+'Step',13.63,heelR,(hi,yh-7))
 expose('Powder',14.47,ground,(138,196))
 expose('Crown',14.25,hood*clipped((125.-y)/17.),(145,113))
 expose('Streamer',14.21,clipped((131.-x)/32.)*clipped((169.-y)/21.),(130,120))
 expose('BackFold',14.18,clipped((y-140.)/11.)*clipped((156.-x)/18.),(126,143))
 expose('FrontFold',14.2,clipped((y-143.)/12.),(148,145))
 expose('Cape',14.23,1.,(144,115))
 return dict(n=t,end=end,offset=loc,hip=[141.,143.],neck=[144.,113.],left=[lo,yy] if near else [hi,yh],right=[hi,yh] if near else [lo,yy])
def build():
 st=Stack(U,224,351,256,(1920,560))
 piv=json.loads((U/'pivots.json').read_text())
 assert len(EXTREMA)==len(TIMES)
 table=[]
 for i,t in enumerate(TIMES):
  table.append(pose(st,i,t,TIMES[i+1] if i+1<len(TIMES) else 352,piv[str(t)]))
 st.dump('layers.json')
 (U/'contacts.json').write_text(json.dumps(table,indent=1))
 print(len(st.layers),'cels',len(table),'holds')
if __name__=='__main__':build()
