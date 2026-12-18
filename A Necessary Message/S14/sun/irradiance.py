"""Light and atmosphere. The broad ambient wash is under the foreground.
The moving foreground flare follows a low-frequency irradiance measurement,
never a moving matte of the actor. Save intensity keys separately for tuning."""
from .lamps import *
from .paint import ramp_fill
def wash(zero,lit):
 zero=np.clip(zero,1.,253.)
 add=np.clip(lit,2.,251.)-zero
 alpha=unit(np.maximum(add/(255.-zero),-add/zero).max(-1)*1.054+.003)
 tint=zero+add/np.maximum(.002,alpha[...,None])
 return np.dstack((u8(tint),u8(alpha*255.)))
def filtered(q,wt,w,h,sigma=.53):
 def low(q):
  a=c.resize(q,(w,h),interpolation=c.INTER_AREA)
  return c.GaussianBlur(a,(5,5),sigma)
 s=low(wt)
 m=low(q*wt[...,None])/np.maximum(.00003,s[...,None])
 return ramp_fill(m,unit(s*1.6))
def crop(n):
 a,b=project(n,960.,525.,1.)
 u=int(a)-204;v=int(b)-210
 return u,max(0,min(816-420,v))
def light(q,n,bg,fg,mask):
 # Measure a smooth additive pool of light on the coat. The extension through
 # its margins is independent of the edge in the final artwork.
 l,t=crop(n)
 s=np.s_[t:t+420,l:l+408]
 y,x=np.indices((420,408),dtype='float32')
 delta=c.subtract(q[s],fg[s],dtype=c.CV_32F)
 m=(mask[s]>243).astype('float32')
 m*=1.-ease(np.abs(delta).max(2),103.,159.)
 m=c.erode(m,np.ones((5,5),'uint8'))
 if m.sum()<49.:
  return np.zeros((140,136,4),'uint8'),np.zeros((70,68,3),'float32')
 d=filtered(delta,m,68,70,.92)
 d=c.GaussianBlur(d,(5,5),.61)
 # Optical scatter rises on the left during the final broad pass. Attenuate
 # the pool at the edge of its field of view without masking it to the cape.
 small=c.resize(d,(136,140),interpolation=c.INTER_CUBIC)
 envelope=ease(abs(x-204.),202.,108.)*ease(abs(y-215.),203.,132.)
 gain=c.resize(envelope,(136,140),interpolation=c.INTER_AREA)
 small=np.clip(small,-1.25,146.)*gain[...,None]
 shade=np.zeros_like(small);shade[:]=[29.,26.,26.]
 return wash(shade,shade+small),d
def field(q,n,bg,glow,mask):
 x0,y0=crop(n)
 base=bg.copy()
 draw(base,glow,[x0+1.,y0-123.,3.,1.,0.])
 # Only the unoccluded surfaces contribute to the illumination model.
 # Reject sharp edges and specular overshoots. The field has one control
 # point for each 16 x 16 square of the master.
 a=base.astype('float32')
 d=c.subtract(q,base,dtype=c.CV_32F)
 w=1.-ease(c.dilate(mask,np.ones((9,9),'uint8')).astype('float32'),7.,89.)
 w[:2]=0.;w[-2:]=0.
 w*=1.-.94*ease(np.abs(d).max(2),63.,127.)
 w*=1.-.82*ease(c.morphologyEx(base[:,:,2],c.MORPH_GRADIENT,np.ones((3,3),'uint8')).astype('float32'),54.,88.)
 broad=filtered(d,w,120,51,.62)
 dim=(480,204)
 def up(a):return c.resize(a,dim,interpolation=c.INTER_CUBIC)
 # One robust reweighting removes isolated fine texture and ink fragments.
 delta=up(broad)
 d1=c.resize(d,dim,interpolation=c.INTER_AREA)
 w1=c.resize(w,dim,interpolation=c.INTER_AREA)
 w1*=1.-.93*ease(np.abs(d1-delta).max(2),12.,30.)
 exact=filtered(d1,w1,120,51,.47)
 zero=filtered(c.resize(a,dim,interpolation=c.INTER_AREA),w1,120,51,.51)
 f=max(.115,exposure(n))
 white=np.clip((up(zero)-8.)/f+8.,2.,245.)
 hue=wash(white,white+up(exact)/f)
 if n<4897:hue[:,:,3]=0
 return c.copyMakeBorder(hue,1,1,1,1,c.BORDER_REPLICATE),exact
def planes():
 env=Scene([D/(k+'.json') for k in ('hills','snow','sunlit','lamps')])
 fig=Scene([D/(k+'.json') for k in ('body','fibre')])
 return env,fig
def solve(n,env,fig):
 q=frame(n)
 bg=env.render(n,lambda dst,o,p,k:o.get('mesh')=='valley' and play(dst,o,p,k))
 fg=bg.copy()
 mask=np.zeros_like(bg)
 for o,p in fig.byframe.get(n,()):
  bgr=textures.get(o['file'])
  draw(fg,bgr,p)
  if o.get('unit')!='shade':
   buf=bgr.copy();buf[:,:,:3]=255
   draw(mask,buf,p)
 mask=mask[:,:,0].copy()
 if n<4912:
  m=exposure(n)
  mix=mask.astype('float32')*(1./255.)
  fg=u8(fg.astype('float32')*(1.-mix[...,None]*(1.-m))+8.*mix[...,None]*(1.-m))
 glow,d=light(q,n,bg,fg,mask)
 vapour,flat=field(q,n,bg,glow,mask)
 return vapour,glow,flat,d
def write(st,n):
 l,t=crop(n)
 st.still('SkyLight_'+str(n),FX/f'SkyLight_{n}.png',6.34,n,n,-5.5,-5.5,s=4.,unit='atmosphere')
 st.still('Halo_'+str(n),FX/f'Halo_{n}.png',8.50,n,n,l+1,t+1,s=3.,unit='halation')
def build(seq):
 env,fig=planes()
 clouds=[];air=[]
 for n in seq:
  a,b,x,y=solve(n,env,fig)
  save(FX/f'SkyLight_{n}.png',a);save(FX/f'Halo_{n}.png',b)
  clouds.append(x);air.append(y)
  if n%10==0:print(n,'light',np.percentile(x,[1,50,99]).round(2),flush=True)
 np.savez_compressed(D/'intensity.npz',sky=np.array(clouds),aura=np.array(air),frames=seq)
def layout(seq):
 st=Stack(D,START,END-1)
 for n in seq:write(st,n)
 st.dump('atmosphere.json')
 for name in ('hills','snow','sunlit','body','fibre','lamps'):
  st.layers.extend(json.loads((D/(name+'.json')).read_text(encoding='utf8'))['layers'])
 st.layers.sort(key=lambda p:p['z'])
 st.dump('work.json')
def sample(seq):
 sc=Scene([D/'work.json'])
 pairs=[];cropimg=[];detail=[]
 for n in seq:
  a=sc.render(n,lambda dst,o,p,k:o.get('mesh')=='valley' and play(dst,o,p,k))
  q=frame(n)
  save(S/f'shadow_{n}.jpg',a)
  e=c.absdiff(a,q)
  l,t=crop(n)
  cut=np.s_[t+27:t+372,l+52:l+352]
  print(n,round(e.mean(),3),round(e[cut].mean(),3),flush=True)
  tile=fit(np.hstack([q,a]),.27)
  c.putText(tile,str(n),(8,23),0,.57,(120,190,254),1,c.LINE_AA)
  pairs.append(tile)
  detail.append(np.hstack([q[cut],a[cut]]))
  if len(pairs)==4 or n==seq[-1]:
   save(S/f'stereo_{n}.jpg',np.vstack(pairs));pairs=[]
   save(S/f'study_{n}.jpg',np.vstack(detail));detail=[]
if __name__=='__main__':
 seq=list(range(START,END))
 sub=[4896,4904,4908,4911,4916,4926,4944,4968,4988,5011,5045,5077,5091,5102,5108,5113]
 if 'test' in sys.argv:seq=sub
 if 'assemble' not in sys.argv:build(seq)
 layout(seq);sample(sub)
