"""Unprinted material in the near camera plane. All output pieces are
cut separately by pan_art.py. The working mosaic is only a registration aid.
"""
from rig import *
PAN_KEYS=[4328,4329,4330,4332,4334,4337,4339,4341,4345,4350,4354,4358,4363,4367,4370,4372,4373,4374,4375]
def exclude_near(n):
 z=np.zeros((1080,1920),np.uint8)
 # The large black lettering, tiny bicolour inscriptions and the
 # independently moving pen stroke. Omit their entire support, not only
 # its darkest texels, so their fine serifs cannot imprint on the hand.
 z[:965,851:1169]=255
 z[:455,1092:1370]=255
 z[288:610,1210:1478]=255
 z[392:458,1440:1600]=255
 z[:205,595:1230]=255
 cv.line(z,(519,773),(1191,0),255,161)
 z[263:672,724:954]=255
 z[33:848,:337]=255 if n>=4338 else 0
 if n>=4376:z[:]=255
 return z
def localize(src,m,rect,interp=cv.INTER_CUBIC):
 l,t,r,b=rect
 return warp(src,chain(m,move(l,t)),(r-l,b-t),True,interp)
def place_near(n,v):
 m=local('A',n)
 x,y=np.rint(-m[:,2]).astype(int)
 rect=(x,y,x+1920,y+1080)
 z=exclude_near(n)
 good=localize(255-z,m,rect,cv.INTER_LINEAR)
 px=localize(v,m,rect)
 w=U(good)/255.
 w[:2]=0.;w[-2:]=0.;w[:,:2]=0.;w[:,-2:]=0.
 return rect,px,w
def mosaic():
 w,h=PAN_SIZE
 total=np.zeros((h,w,3),U)
 cnt=np.zeros((h,w),U)
 for n,v in grab(PAN_KEYS):
  rect,tex,opacity=place_near(n,v)
  weight=opacity*(1. if 4332<=n<=4370 else .9)
  total[box(rect)]+=U(tex)*weight[:,:,None]
  cnt[box(rect)]+=weight
  if n%4==0:print('sweep',n,flush=True)
 block0=u8(total/np.maximum(cnt,.001)[:,:,None])
 return block0,cnt
def guide_colors():
 path=FIRE/'material'
 img=cv.imread(str(path/'guide.png'))
 mask=cv.imread(str(path/'both_known.png'),0)
 return img,mask
def paint_guide(q,region):
 # F4310 world to the common, partly painted fire-scene proxy.
 m=chain(sr(1.15,840.,384.),inv(BOARDS[q]))
 img,mask=guide_colors()
 return localize(img,m,region),localize(mask,m,region,cv.INTER_LINEAR)
def nearest(plate,covered):
 # Extend the very edge of the paper behind the aperture.
 _,tags=cv.distanceTransformWithLabels(1-np.uint8(covered),cv.DIST_L2,5,labelType=cv.DIST_LABEL_PIXEL)
 pos=np.flatnonzero(covered)
 lookup=np.zeros((len(pos)+1,3),np.uint8);lookup[1:]=plate[covered]
 return lookup[tags]
def complete(a,w):
 cols,hit=paint_guide('A',(0,0,*PAN_SIZE))
 valid=w>.003
 dummy=nearest(a,valid)
 delta=U(dummy)-U(cols)
 weight=U(valid)*U(hit)/255.
 cell=(96,40)
 est=blur(area(delta*weight[:,:,None],cell),1.4)
 k=blur(area(weight,cell),1.4)
 corr=up(est/(k+.005)[:,:,None],PAN_SIZE)
 fresh=u8(U(cols)+corr)
 base=U(dummy)+(U(fresh)-U(dummy))*fade(U(hit),100.,235.)[:,:,None]
 blend=fade(w,.005,.49)
 base=u8(base+(U(a)-base)*blend[:,:,None])
 missing=~valid
 gaps=np.uint8((cv.dilate(np.uint8(valid),None,iterations=6)>0)&missing)
 if gaps.any():base=cv.inpaint(base,gaps,5.,cv.INPAINT_NS)
 return base
def make():
 a,w=mosaic()
 z=complete(a,w)
 stage=cv.addWeighted(z,1.18,blur(z,1.34),-.18,0.)
 put(QA/'pan_stock.png',stage)
 put(QA/'pan_valid.png',u8(clip(w)*255.))
 dump('pan',stage)
 dump('joined',u8(255.*np.sqrt(clip(w*.09))))
 grid(stage,'pan_grid',(0,0,*PAN_SIZE),100,2230)
 grid(stage[:1160,0:1640],'pan_left',(0,0,1640,1160),100,1450)
 grid(stage[:,1100:],'pan_right',(1100,0,*PAN_SIZE),100,1690)
 print('known fraction',np.mean(w>.1))
def stock():return load('pan_stock.png')
if __name__=='__main__':make()
