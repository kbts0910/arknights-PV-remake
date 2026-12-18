"""Silhouette tracing. Loose dark and pale strands use different density keys."""
from poses import *
from Studio.layers import over

def clear_snow(src,body,head,n):
 # Short bright points over blue fabric and the colder blue hair tips.
 # Conceal them on the cloth and place them on a separate moving exposure.
 sample=src[303:,:]
 g=sample[:,:,1]
 base=c.morphologyEx(g,c.MORPH_OPEN,c.getStructuringElement(c.MORPH_ELLIPSE,(17,17)))
 t=c.subtract(g,base)
 inside=c.erode(u8(np.maximum(body,head)[303:]*255.),np.ones((17,17),'uint8'))
 candidate=(t>=15)&(inside>249)&(base<122)&((g<212)|(base<86))
 candidate[:149]&=(g[:149]<188)&(base[:149]<86)&(t[:149]>46)
 if n>=2580:candidate[:200]=False
 count,labels,boxes,_=c.connectedComponentsWithStats(candidate.astype('uint8'))
 accepted=np.zeros(count,'uint8')
 for i,(x,y,w,h,k) in enumerate(boxes):
  if i==0 or k<6 or k>1400 or w>35 or h>50 or h<w*.79:continue
  peak=t[y:y+h,x:x+w]
  if peak.max()<21:continue
  if y<151 and h<12:continue
  # Avoid rebuilding the shoulder highlight and the gold rim as falling snow.
  if y<238 and not(y>157 and w<8 and h>10):continue
  if w>10 and h<12:continue
  accepted[i]=1
 chosen=accepted[labels]
 if not chosen.any():return src,None
 mask=c.dilate(chosen,np.ones((7,7),'uint8'))*255
 plate=src.copy()
 plate[303:]=c.inpaint(sample,mask,5,c.INPAINT_TELEA)
 d=np.maximum(0.,sample[:,:,1].astype('float32')-plate[303:,:,1].astype('float32'))
 a=unit(d/np.maximum(26.,235.-plate[303:,:,1]))*unit(mask)
 particle=cut(a,sample,plate[303:])
 particle[a<.02]=0
 return plate,particle

def silhouette(src,bg,n):
 mid,yt,yc,ys=centers(n)
 front=n>=2575
 tail=long_wind(n)
 fg=src[:,:,1].astype('float32')
 gg=bg[:,:,1].astype('float32')
 diff=c.absdiff(bg,src).astype('float32')
 delta=np.maximum(diff[:,:,1],np.maximum(.68*diff[:,:,0],.78*diff[:,:,2]))
 delta=blur(delta,.44)
 inner=core(n,mid,yt,yc)
 if n>=2583:
  skin=keyshape(face(n),1.8,smooth=True)
  inner=np.maximum(inner,skin)
 jaw=cheek(n)
 if jaw is not None:inner=np.maximum(inner,jaw)
 # Body support excludes the two field crosses and the blurred weapon.
 dark_threshold=np.interp(n,[2594,2596,2597,2598],[151.,157.,172.,197.])
 raw=((fg<dark_threshold)&(Y>yc-24)).astype('uint8')
 raw[:,0:45]=0
 raw[400:680,1520-X0:]=0
 count,comps,boxes,_=c.connectedComponentsWithStats(raw)
 valid=np.zeros(count,'uint8')
 for i,(x,y,w,h,k) in enumerate(boxes):
  if i>0 and (k>5000 or (k>470 and y>=718 and x>74 and x<350)):valid[i]=255
 dense=valid[comps]
 closed=np.zeros_like(dense)
 c.drawContours(closed,c.findContours(dense,c.RETR_EXTERNAL,c.CHAIN_APPROX_SIMPLE)[0],-1,255,-1)
 # Distance feathering is useful on the defocused shoulder, especially at F2598.
 dilate=15 if n<2597 else 31
 gate_body=blur(c.dilate(dense,np.ones((dilate,dilate),'uint8')).astype('float32')/255.,3 if n<2597 else 5)
 # Preserve the cloak edge, with translucency in the outermost pixels.
 body=unit((gg-fg-5.)/117.)*gate_body
 body=np.maximum(body,fade(fg,dark_threshold+10,dark_threshold-10)*gate_body)
 body=np.maximum(body,c.erode(closed,None).astype('float32')/255.)
 # Blue-black strands can be very fine and lie far from the denser white crown.
 # Only allow the lighter key inside its hand-drawn moving silhouette.
 lo=np.interp(n,[2482,2596,2598],[4.3,4.3,2.4])
 ink=unit((delta-lo)/49.)*fade(delta,lo,lo+4.)
 ink=np.maximum(ink,fade(delta,19.,56.))
 # White highlights profit from the full alpha recovery above the yellowish paper.
 intensity=np.maximum.reduce([np.maximum(0.,src[:,:,j].astype('float32')-bg[:,:,j])/
                      np.maximum(5.,255.-bg[:,:,j]) for j in range(3)])
 ink=np.maximum(ink,intensity*fade(delta,4,11))
 # Skip the luminous horizontal edge in gaps between the hair and the collar.
 frame_guard=fade(abs(Y-433.),12.,30.)
 ink*=np.maximum.reduce([frame_guard+0*ink,fade(delta,18.,32.),inner])
 band=fade(X,mid-425,mid-393)*fade(X,mid+430,mid+389)
 amid=band*fade(Y,yc+27,yc+9)
 if n>=2574:
  # A detached strand swings far out on the left above the shoulder.
  xline=np.interp(n,[2574,2577,2581,2585,2594],[728,716,814,819,798])
  short=fade(abs(X-xline),130,80)*fade(Y,yc+70,yc+40)
  amid=np.maximum(amid,short)
 ink[:4]*=fade(delta[:4],20,38)
 keep=unit(np.maximum(inner,ink)*amid)
 # Low-contrast flecks have no connection to the head. They belong to the field.
 test=(keep>.026).astype('uint8')
 count,comps,boxes,_=c.connectedComponentsWithStats(c.dilate(test,None))
 valid=(boxes[:,4]>94).astype('float32');valid[0]=0
 keep*=valid[comps]
 # Paper colours at the horizon can differ slightly from the measured
 # underpaint. Keep low-density wisps only next to traced outlines.
 neighbor=c.dilate((keep>.21).astype('uint8'),np.ones((11,11),'uint8'))
 keep*=blur(neighbor.astype('float32'),1.22)
 keep*=np.maximum(fade(keep,.016,.075),inner)
 sweep=flying(n)
 if sweep is not None:
  # Recover low-opacity fibres through the white horizon and motion blur.
  subtle=unit((delta+1.)/33.)*sweep
  keep=np.maximum(keep,subtle)
 if tail is not None:
  if n>=2595:
   base=np.maximum(keep,body)
   tail=blur(tail,float(2+(n-2595)*2.5))
  # Isolate warm pale fibres separately, including the soft dark-blue end.
  gold=unit((delta-2.2)/26.)*fade(delta,2.,5.7)
  gold=np.maximum(gold,fade(delta,17.,36.))
  keep=np.maximum(keep,gold*tail)
 alpha=np.maximum(body,keep)
 clean,particle=clear_snow(src,body,keep,n)
 img=cut(alpha,clean,bg)
 if n>=2595:
  # Recovery of the unassociated ink must not cancel the geometric feather.
  post=np.maximum(fade(base,.005,.12),unit(tail*1.27))
  img[:,:,3]=u8(img[:,:,3]*post)
 return img,particle

def look(ids):
 field=Scene([D/'meadow/layers.json'])
 out=[]
 grid=(72+23*((X//35+Y//35)%2)).astype('uint8')
 matte=np.repeat(grid[:,:,None],3,axis=2)
 for n,src in active(ids):
  bg=field.render(n)[:,X0:X1].copy()
  src=src[:,X0:X1].copy()
  img,particle=silhouette(src,bg,n)
  frame=bg.copy()
  over(frame,img)
  if particle is not None:over(frame[303:],particle)
  v=matte.copy();over(v,img)
  diff=c.absdiff(src,frame)
  print(n,round(diff.mean(),2),round(diff[:418].mean(),2),round(diff[418:].mean(),2),round(np.percentile(diff,99.99),1),int(diff.max()),int((diff>15).sum()//3),flush=True)
  save(R/'silhouette'/f'alpha{n}.jpg',v)
  save(R/'silhouette'/f'comp{n}.jpg',frame)
  save(R/'silhouette'/f'diff{n}.jpg',u8(diff.astype('float32')*5.))
  tile=fit(v,.347)
  c.putText(tile,str(n),(6,18),0,.58,(63,113,239),1,c.LINE_AA)
  out.append(tile)
 while len(out)%3:out.append(np.zeros_like(out[0]))
 save(R/'Silhouettes.jpg',np.vstack([np.hstack(out[i:i+3]) for i in range(0,len(out),3)]))
if __name__=='__main__':
 look([2482,2493,2502,2514,2524,2535,2547,2567,2574,2577,2579,2581,2584,2586,2589,2593,2596,2598])
