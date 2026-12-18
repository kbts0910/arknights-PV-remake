"""Reconstruct isolated title masks, white arcs, repeated and Gothic type."""
from Studio.source import *
from Studio.layers import Stack,Scene,state
import json
D=ROOT/'S03/graves'
R=D/'review'
def rgba(alpha,ink=(254,254,254)):
 out=np.zeros(alpha.shape+(4,),np.uint8)
 out[:,:,:3]=ink
 out[:,:,3]=u8(alpha*255.)
 return out

def light(im,mode='normal'):
 v=im[:,:,1].astype('float32')
 blur=c.GaussianBlur(c.erode(np.minimum(v,79),np.ones((7,7),np.uint8)),(13,13),2.5)
 q=unit((v-blur-3.)/(248.-blur))
 if mode=='corner':return q*unit((v-56.)/31.)
 if mode=='arc':
  vicinity=c.dilate((v>113).astype('uint8'),np.ones((25,25),'uint8'))
  return np.maximum(q*unit((v-55.)/24.)*vicinity,q*unit((v-94.)/22.))
 return q*unit((v-63.)/28.)

def black(im):
 v=im[:,:,1].astype('float32')
 field=np.minimum(75.,v)
 q=c.morphologyEx(field,c.MORPH_CLOSE,c.getStructuringElement(c.MORPH_ELLIPSE,(37,37)))
 bg=c.GaussianBlur(q,(15,15),4.1)
 dark=unit((bg-v-1.)/np.maximum(9.,bg-5))
 return dark*unit((bg-v-3)/11.)*unit((bg-12.)/22.)

def band(im,x,y,w,h):
 return im[y:y+h,x:x+w]
def polygon(size,pts):
 m=np.zeros(size,np.float32)
 c.fillPoly(m,[np.array(pts,np.int32)],1.)
 return m

def make_plates():
 frames=dict((n,a[132:948].copy()) for n,a in grab([1129,1156,1186,1194,1200,1212,1216,1219,1221,1222,1230,1236],False))
 plates={}
 corner=np.median([band(frames[n],1620,0,300,113) for n in [1129,1156,1186,1219]],axis=0)
 ca=light(corner,'corner')
 plates['cornerVerse']=(1620,0,rgba(ca[:25]),178)
 plates['cornerLines']=(1620,61,rgba(ca[61:]),179)
 im=frames[1221]
 # The two paper-coloured lines receive the small blur at their own depth.
 white=light(band(im,374,398,712,123))
 plates['GroundOnThe']=(374,398,rgba(white[:,:316]),130)
 plates['GroundWhite']=(731,398,rgba(white[:,357:]),131)
 white=light(band(im,736,648,355,103))
 white*=c.dilate((white>.62).astype('float32'),np.ones((23,23),'uint8'))
 plates['GroundEcho']=(736,648,rgba(white),131.5)
 # Delicate light traces extend beneath the lower matte beyond the cut.
 a=light(band(im,0,377,565,439),'arc')
 a[:136,358:]=0
 end=light(band(frames[1236],0,793,565,23),'arc')
 a=np.vstack([a,end[-15:]])
 plates['GroundSpark']=(0,377,rgba(a),133)
 # The black type is a tonal loss on a moving background. Determine local
 # density in multiple exposures after registering the glyphs, to reject wire.
 inks=[]
 for n,y in [(1194,25),(1200,20),(1212,8),(1216,4),(1219,1),(1221,0)]:
  trial=band(frames[n],643,362+y,753,382)
  inks.append(black(trial))
 inks=np.array(inks)
 b=inks[-1]*.53+np.median(inks[-3:],axis=0)*.32+np.median(inks,axis=0)*.15
 # Narrow custom pen paths reserve only the black letters and their outer
 # spatters. Keep the white repeat and the passing foreground wire separate.
 yy,xx=np.indices(b.shape,dtype=np.float32)
 m=np.zeros_like(b)
 def line(points,w):
  c.polylines(m,[np.array(points,np.int32)],False,1.,w,c.LINE_AA)
 # G
 line([(161,151),(162,121),(148,109),(124,99),(91,99),(67,112),(48,142),(46,177),(55,207),(74,225),(99,249),(128,235),(157,217),(165,203)],23)
 line([(115,170),(167,169),(171,237)],24)
 line([(75,219),(85,256),(88,312)],38)
 line([(103,244),(90,318),(85,350)],24)
 # R
 line([(207,231),(207,100),(240,102),(256,117),(240,137),(208,138)],24)
 line([(192,238),(221,238)],14)
 line([(224,140),(237,147),(254,223),(272,238),(254,235)],22)
 # O
 line([(350,40),(346,72),(312,106),(286,133),(279,159),(288,201),(306,224),(349,252),(383,232),(405,208),(414,172),(411,143),(392,116),(368,90),(350,40)],23)
 line([(347,231),(348,283)],22)
 # U
 line([(432,99),(459,99)],16)
 line([(481,99),(507,99)],16)
 line([(445,101),(445,212),(450,231),(465,250),(480,236),(494,221),(494,100)],21)
 line([(465,231),(466,282)],19)
 # N
 line([(520,99),(529,100),(582,234)],23)
 line([(529,105),(529,235)],12)
 line([(582,99),(582,227)],13)
 line([(516,236),(541,236)],13)
 line([(572,101),(594,101)],14)
 # D
 line([(609,100),(623,101),(623,233),(609,237)],21)
 line([(622,101),(651,89),(661,61),(663,87),(697,127),(706,154),(706,189),(691,211),(669,245),(625,231)],23)
 line([(663,235),(665,269)],23)
 m=c.GaussianBlur(m,(11,11),2.45)
 L=band(im,643,362,753,382)[:,:,1].astype('float32')
 b=(.51*b+.49*unit((44.-L)/32.))*m*unit((43.-L)/23.)
 # A crossing black wire covers the terminal of D. Recover its join with
 # the stem instead of importing the moving silhouette.
 guard=unit((xx-600.)/21.)*unit((yy-196.)/24.)
 fix=np.zeros_like(b)
 c.polylines(fix,[np.array([(604,233),(625,233),(639,235),(656,240),(668,242),(692,212),(704,197)],np.int32)],False,1.,9)
 c.line(fix,(623,203),(623,233),1.,11)
 fix=c.GaussianBlur(fix,(7,7),1.7)
 rng=np.random.default_rng(307)
 fix=unit(fix*(1.06+.16*rng.standard_normal(fix.shape,dtype=np.float32)))
 b=b*(1.-guard)+np.maximum(.97*fix,b*unit((yy-228.)/5.))*guard
 plates['GroundInk']=(643,362,rgba(b,(5,2,3)),125.)
 # The negative repeat below the second white line shares the same pen
 # pressure. Its upper trim slopes toward the right.
 echo=b[205:333].copy()
 echo*=unit((yy[:128]-16+xx[:128]*.013)/1.3)
 echo*=unit((121.-yy[:128])/81.)
 plates['GroundInkEcho']=(643,709,rgba(echo,(5,2,3)),124.)
 return plates
def build():
 data=np.loadtxt(R/'words.csv',delimiter=',')
 st=Stack(D,1097,1221)
 plates=make_plates()
 for name,(x,y,img,z) in plates.items():
  if name.startswith('corner'):
   st.still(name,img,z,x=x,y=y)
   continue
  j=7 if name=='GroundSpark' else 10 if 'Ink' in name else 1
  keys=[]
  for row in data[:33]:
   n=int(row[0])
   dx,dy=row[j:j+2]
   if n==1221:dx=dy=0
   keys.append([n,x+dx,y+dy,1.,1.,0.])
  st.track(name,img,z,keys)
 st.dump('ground.json')
 common=Stack(D,1221,1221)
 for obj in st.layers:
  common.layers.append({**obj,'keys':[[1221,*state(obj['keys'],1221)]]})
 common.dump('overlay.json')
 test=Scene([D/'overlay.json'],bg=87)
 save(R/'overlay_flat.jpg',test.render(1221)[345:815,:1430])
 for part in ['GroundInk','GroundInkEcho']:
  save(R/(part+'.jpg'),np.repeat((255-plates[part][2][:,:,3:]),3,axis=2))
if __name__=='__main__':build()
