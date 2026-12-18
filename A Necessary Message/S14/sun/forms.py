"""Scarlet thread, hems and variable foot focus.
Only the two exposed tips of the thread are recovered from local transmission
measurements. The foreground cord uses a vector path over the dark cloth."""
from .panoply import *
from .floor import play
from scipy.ndimage import median_filter
def tip(n):
 t=np.array([4910,4930,4950,4960,4970,4977,4983,4991,4997,5004,5010,5017,5023,5031,5040,5047,5053,5061,5067,5073,5095,5113])
 y=np.array([0.,0.,.04,.11,.47,1.52,3.31,5.99,7.85,9.1,9.55,9.48,8.7,7.6,6.1,4.8,2.64,.45,.14,.15,.17,.08])
 return np.interp(n,t,y)
def stance(n,x0,y0):
 # Height and width of a perpendicular card differ slightly under the tilt.
 # Keep the registration point of each piece close to its physical centre.
 a,b=project(n,OX+x0,OY+y0,1.)
 c1,d=project(n,OX+x0,OY+y0+1.,1.)
 e,f=project(n,OX+x0+1.,OY+y0,1.)
 return a,b,((d-b)+(e-a))*.5
def register(st,tag,z,bgr,matte,frames,sigma=.46,opacity=None,kind='garment'):
 if np.max(matte)<.006:return
 a=matte.astype('float32')
 if sigma>.2:a=c.GaussianBlur(a,(0,0),sigma)
 rgb=np.broadcast_to(np.float32(bgr),(*a.shape,3)).copy()
 patch=np.dstack([u8(rgb),u8(a*255.)])
 x,y,w,h=c.boundingRect(patch[:,:,3].copy());l=max(0,x-3);t=max(0,y-3)
 patch=patch[t:y+h+4,l:x+w+4]
 cx=l+patch.shape[1]*.5-.5;cy=t+patch.shape[0]*.5-.5
 keys=[]
 for n in frames:
  px,py,s=stance(n,cx,cy)
  power=1. if opacity is None else opacity(n)
  keys.append([n,px-s*(cx-l),py-s*(cy-t),s,power,0])
 st.track(tag,save(BODY/(tag+'.png'),patch),z,keys,unit=kind,pin=[l,t])
def feather(n):
 # Wind reaches the narrow outside strip before the dense end by the calf.
 dx=tip(n)
 v=vertices('Tail')
 x,y=v.T.copy()
 weight=ease(y,162.,200.)*ease(x,52.,65.)
 x+=dx*weight
 y+=.24*dx*weight
 x[9:16]-=dx*.21
 y[9:16]-=dx*.02
 x[3:6]+=dx*np.float64([.20,.08,.0])
 return raster(np.c_[x,y])
def body():
 st=Stack(D,START,END-1)
 sequence=list(range(START,END))
 drawings=strokes()
 for name,(paint,mask) in drawings.items():
  z=LEVELS[name]
  if name=='Tail':
   dates=[4900,4952]+list(range(4960,5066,3))+[5066,5114]
   for a,b in zip(dates,dates[1:]):
    matte=feather((a+b-1)//2)
    register(st,name+'_'+str(a),z,paint,matte,range(a,b),.45,kind='tail')
  elif name in ['RidingBoot','PaleLeg','BoundLeg']:
   # The defocus increases with distance from the focus plane towards the toes.
   # Use separate mixtures, preserving the density of the tiny visible ankles.
   if name=='RidingBoot':
    dates=[4900,4940,4962,4976,4986,4993,5000,5010,5020,5030,5041,5055,5066,5082,5099,5114]
    levels=[.47,.57,.73,.94,1.16,1.35,1.62,1.82,2.04,2.17,2.32,2.44,2.57,2.73,2.76]
   else:
    dates=[4900,4975,4993,5014,5045,5077,5114]
    levels=[.43,.62,.74,.81,.92,1.07]
   for a,b,r in zip(dates,dates[1:],levels):
    register(st,name+'_'+str(a),z,paint,mask,range(a,b),r,kind='boot')
  else:
   sigma={'Crown':.27,'Collar':.32,'Wing':.35,'Blade':.38,'Sleeve':.38,'Coat':.41}
   register(st,name,z,paint,mask,sequence,sigma[name])
 x,y=grid()
 solar=.33*np.exp(-.5*(((x-97.7)/44.)**2+((y-235.5)/5.3)**2))
 close=np.exp(-.5*(((x-98.)/11.6)**2+((y-235.1)/1.23)**2))
 near=.39*close
 for k,a in enumerate([solar,near]):
  register(st,['SnowOcclusion','FootTouch'][k],6.48+k*.03,[16,13,13],a,sequence,.4,kind='shade')
 st.dump('body.json')
def combined(n):
 stack=Scene([D/'hills.json',D/'snow.json',D/'body.json']+([D/'fibre.json'] if (D/'fibre.json').exists() else []))
 return stack.render(n,lambda dst,o,p,k:o.get('mesh')=='valley' and play(dst,o,p,k))
def test():
 out=[];detail=[]
 for n in [4915,4927,4953,4968,4982,4994,5010,5040,5074,5113]:
  art=combined(n)
  x,y=lattice()
  u,v=project(n,x,y,1.)
  q=c.remap(art,u.astype('float32'),v.astype('float32'),c.INTER_LINEAR)
  orig=aligned()[n-START]
  crop=np.s_[19:247,29:228]
  tile=fit(np.hstack([orig[crop],q[crop]]),1.48)
  c.putText(tile,str(n),(6,22),0,.6,(240,244,255),1,c.LINE_AA)
  out.append(tile)
  print(n,round(c.absdiff(orig,q)[crop].mean(),3),flush=True)
  if n in [4915,4968,5010]:save(S/f'contrast_{n}.jpg',fit(np.hstack([orig[crop],q[crop],u8(c.absdiff(q,orig)[crop]*2.2)]),2.2))
 for j in [0,4,8]:save(S/f'engraving_{j}.jpg',np.vstack([np.hstack(out[i:i+2]) for i in range(j,min(10,j+4),2)]))
if __name__=='__main__':
 if 'test' not in sys.argv:body()
 test()
