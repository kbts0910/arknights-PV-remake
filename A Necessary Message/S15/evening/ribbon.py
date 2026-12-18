"""The red cloth is attached to the stem, with light travelling over it.

The moving width, centreline and highlight are measured on the exposed
ribbon after projection of the pin. Each new exposure gets its own narrow
sheet of paint. The pin and branch stay on the tree layer.
"""
from flight import *
CLOTH=D/'ribbon'
CLOTH.mkdir(exist_ok=True)
NX,NY,NR,NB=STRIP
GY,GX=np.indices((NB-NY,NR-NX),dtype='float32')
GY+=NY;GX+=NX
KNOT=camera()['BareTree']
START=5405
STOP=5615
def negative(n,back):
 # The opening aperture is composed last. Undo just the one or two
 # antialiased rows that touch the paint during the first exposures.
 y,z,_,edge=aperture(n)
 front=take(n,STRIP).copy().astype('float32')
 for i,a in enumerate(edge):
  j=z-1-NY-i
  if j<0 or j>=len(front):continue
  if a<.59:
   front[j]=back[j]+(front[j-1]-back[j-1])*float(.55 if a<.24 else .88)
  else:front[j]/=a
 front[GY>=z]=back[GY>=z]
 return np.clip(front,0.,255.)
def linefit(proof,xpin,ypin,xlimit,n):
 # The cost prefers a smooth tangent but permits the sudden bend just
 # below the hottest point. Local changes in ink width do not move the
 # pin. The crest and free end have much more room to swing than the knot.
 a=int(np.floor(xpin))-NX
 b=int(np.ceil(xlimit))+1-NX
 signal=c.GaussianBlur(proof,(5,9),1.,sigmaY=1.72)[:,a:b]
 s=(GX[:,a:b]-xpin)/(xlimit-xpin)
 y=GY[:,a:b]
 guide=ypin+np.interp(n,[5403,5433,5497,5568,5608],[12.,22.,15.,4.,0.])*np.sin(s*np.pi)-s*8.
 penalty=.92*((y-guide)/(np.minimum(42.,5.5+68.*s)))**2
 merit=np.minimum(signal,7.4)-penalty
 # Batch all candidate rows for a given x at once.
 penalty_step=np.float32([1.2,.29,0.,.29,1.2])[:,None]
 prev=merit[:,0].astype('float32')
 parent=np.zeros_like(merit,dtype='int32')
 index=np.arange(len(prev))
 for i in range(1,merit.shape[1]):
  d=np.pad(prev,(2,2),constant_values=-1.e5)
  options=np.stack([d[j:j+len(prev)] for j in range(5)])-penalty_step
  move=np.argmax(options,0)
  parent[:,i]=index+move-2
  prev=options[move,index]+merit[:,i]
 out=[int(np.argmax(prev))]
 for i in range(merit.shape[1]-1,0,-1):out.append(parent[out[-1],i])
 path=gaussian_filter1d(np.asarray(out[::-1],dtype='float32'),1.04)+NY
 xx=np.arange(a,b)+NX
 return xx,path
def weave(n):
 subj=paper('strip',n)
 back=subj.astype('float32')
 src=negative(n,back)
 df=src-back
 # Thin, near-horizontal knot vs. broad end. The right edge has a few
 # very dark loops in the last third of the shot.
 x0,y0=project(n,KNOT,986.,821.)
 xe,ye=project(n,KNOT,1142.,821.)
 s=(GX-x0)/(xe-x0)
 brightness=opacity(n)
 norm=np.maximum(3.2,brightness*8.75)
 dark=-df[:,:,1]*.65-df[:,:,0]*.35
 fire=(df[:,:,2]-.62*df[:,:,1]-.38*df[:,:,0])
 spark=df[:,:,2]
 proof=np.maximum.reduce([dark,fire*.71,spark*.95])
 signal=unit((proof-.24*norm)/(2.2*norm))*7.4
 # Do not mistake the small eastern grave for a fold in the cloth.
 signal[(s<0.)|(s>1.01)|(GY>y0+30.)]=0.
 grave=(GX>1054.)&(GX<1104.)&(GY>y0+21.)
 signal[grave]*=.14
 if n<=5426:signal[GY<y0-3.5]*=.045
 xx,y=linefit(signal,x0,y0,xe,n)
 dy=np.abs(GY-np.interp(GX,xx,y))
 width=4.35+1.73*fade(s,.07,.32)+3.76*fade(s,.64,.93)
 edge=fade(dy,width+1.25,width-2.3)
 region=fade(GX,x0-3.6,x0+.28)*fade(GX,xe+8.5,xe+.8)
 if n<5416:
  span=np.interp(n,[5405,5406,5408,5411,5414,5416],[21.,32.,43.,58.,73.,88.])
  region*=fade(GX-x0,span+2.,span-1.)
 if n<5424:region*=fade(GY-y0,-6.,-1.3)
 hard=fade(proof,.29*norm,1.12*norm)
 # The silhouette edge remains semitransparent when it crosses the glare
 # on the right, including the few almost invisible folds at F5458.
 matte=edge*region*np.maximum(hard,.57*blur(hard,.81))
 matte*=fade(np.abs(df).max(2),.12*norm,.56*norm)
 matte[GY>=aperture(n)[1]]=0.
 # Infer the cold cloth hiding beneath the gold glint. The heat mark is
 # an independent overprint with its own optical density.
 tone=unit((fire-.64*norm)/(2.78*norm))*fade(s,-.005,.078)
 glow=unit(tone+fade(spark,.8*norm,1.8*norm))
 glow*=fade(dy,width+.5,width-1.7)*region
 glow*=fade(proof,.54*norm,1.63*norm)
 cool=src.copy()
 intensity=fade(proof,1.5,2.9*norm)
 redFloor=back[:,:,2]-intensity*brightness*14.6
 greenFloor=back[:,:,1]-intensity*brightness*24.2
 cool[:,:,2]-=np.maximum(src[:,:,2]-redFloor,0.)*glow
 cool[:,:,1]-=np.maximum(src[:,:,1]-greenFloor,0.)*glow
 cold=mattecut(u8(cool),subj,matte,threshold=norm*.28,allow=.011)
 field=subj.copy();over(field,cold)
 heat=mattecut(u8(src),field,matte*unit(glow*2.4),threshold=norm*.33,allow=.007)
 final=field.copy();over(final,heat)
 return subj,src,cold,heat,final,xx,y
def presentation(n,out):
 base,front,cold,heat,final,xx,y=out
 scale=1.27 if n<5588 else 2.97
 obs=front.copy();obs[GY>=aperture(n)[1]]=0.
 pred=final.copy();pred[GY>=aperture(n)[1]]=0.
 coldview=np.full_like(base,[94,94,94]);over(coldview,cold)
 hotview=np.full_like(base,[38,30,27]);over(hotview,heat)
 paint=base.copy();paint[:]=u8(paint*1.46)
 c.polylines(paint,[np.rint(np.column_stack([xx-NX,y-NY])).astype('int32')],False,(220,249,200),1,c.LINE_AA)
 diag=c.absdiff(u8(obs),pred)
 tile=np.hstack((u8(obs*scale),u8(pred*scale),u8(coldview*1.26),u8(hotview*scale),paint,u8(diag*6.)))[30:129]
 c.putText(tile,str(n),(4,20),0,.49,(199,218,244),1,c.LINE_AA)
 return tile
DATES=[5404,5408,5414,5420,5424,5431,5437,5446,5458,5464,5470,5481,5490,5504,5510,5516,5536,5548,5558,5574,5585,5591,5599,5610]
def drawloop(check=False):
 st=stack(CLOTH)
 card=[];paths=[]
 timing=time.monotonic()
 for n in DATES if check else range(START,STOP+1):
  out=weave(n)
  back,ref,cold,hot,final,x,y=out
  if n in DATES:
   card.append(presentation(n,out))
   v=abs(ref-final)[(GX>=x[0])&(GX<x[-1]+5.)&(GY>y[0]-26.)&(GY<y[0]+28.)]
   print(n,round(y[0],1),round(y[-1],1),round(v.max(),1),round(v.mean(),2),len(st.layers),round(time.monotonic()-timing,1),flush=True)
   if len(card)==8:
    save(R/('Scarlet_'+str(n)+'.jpg'),np.vstack(card));card=[]
  if check:continue
  for key,p,z in [('Silk',cold,22.3),('Gleam',hot,22.55)]:
   if p[:,:,3].max()>=5:stamp(st,key+'_'+str(n),p,z,n,x=NX,y=NY,pad=2)
  positions=np.interp(np.linspace(x[0],x[-1],33),x,y)
  paths.append([n,x[0],x[-1],*positions])
 if not check:
  st.dump()
  np.savetxt(D/'wind.csv',np.array(paths),fmt='%.4f',delimiter=',',header='n,x0,x1,'+','.join('y%02d'%i for i in range(33)))
  print('Ribbon ready',len(st.layers),flush=True)
if __name__=='__main__':drawloop('check' in sys.argv)
