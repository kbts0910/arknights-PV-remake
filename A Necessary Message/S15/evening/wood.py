"""Expose steel, snow clumps, roots, bark and hollow branch cutouts.
The farthest left and right steel appear only as the camera draws back.
Their hidden extremities are registered from a later exposure."""
from marks import *
ART=D/'paints'
ART.mkdir(exist_ok=True)
def cel(st,tag,rgba,z,rect,k,start=SCENERY,last=5618,opacity=None,padding=3):
 x0,y0,x1,y1=rect
 if rgba.shape[2]==4:
  if not np.any(rgba[:,:,3]):return
  left,top,right,bottom=bbox(rgba[:,:,3],padding)
  x0+=left;y0+=top
  rgba=rgba[top:bottom,left:right]
 times=list(range(start,last,5))+[last]
 if opacity is not None:times=list(range(start,last+1))
 keys=[anchor(n,k,x0,y0,1. if opacity is None else opacity(n)) for n in times]
 return st.track(tag,save(st.dir/(tag+'.png'),rgba),z,keys,rate=k,pin=[x0,y0])
def underfill(src,mask):
 # Inpaint just the occlusion. Avoid artificial dark strokes wherever the
 # original contour lay under a compressed tile.
 return c.inpaint(src,(mask>.101).astype('uint8'),5.2,c.INPAINT_NS)
@functools.lru_cache(1)
def original():
 out=np.zeros((1080,1920,3),'uint8')
 out[132:948]=shot(REF)
 return out
def shade(src,base,fence,bias=4.6,threshold=2.):
 # Pigment brought forward from the reconstructed backing. Strong alpha at
 # the core and no pasted-on sky or snow on either side of a hairline.
 ref=base.astype('float32')
 delta=src.astype('float32')-ref
 mx=delta.max(2);mn=-delta.min(2)
 ink=ref-np.float32([14.,10.,12.])
 power=np.max(-delta/np.maximum(5.,ink),2)
 bound=np.maximum(delta/(256.-ref),-delta/(1.+ref)).max(2)
 opacity=unit(np.maximum(bound,np.maximum(power,.06))*1.06)
 weight=fade(np.maximum(mx*.85,mn),threshold*.49,bias)
 keep=unit(fence*weight)
 return restore(src,base,keep,opacity,pad=1)
def blade_layers(st,clean):
 marks=cover_marks()
 for i,(name,number,rect) in enumerate(GRAVES):
  k=marker_k(number)
  p=wide(name,rect)
  if name in ('OuterWest','Sentinel','OuterEast'):
   # Extrapolate the few pixels of steel still concealed at F5516.
   d={'OuterWest':5586,'Sentinel':5565,'OuterEast':5565}[name]
   y,x=np.indices(p.shape,dtype='float32')
   u,v=project(d,k,x+rect[0],y+rect[1])
   shifted=remap(shot(d),u,v-132.)
   # Match the local exposure at the neutral date by registered side snow.
   scale=1.26 if d==5565 else 1.83
   mark=u8(shifted.astype('float32')*scale)
   b=underfill(mark,p)
   p*=fade(u,0.,2.)*fade(u,1919.,1917.)
  else:
   mark=original()[view(rect)]
   b=clean[view(rect)]
  artwork=shade(tint(mark),tint(b),p,bias=4.8)
  cel(st,name,artwork,12.2+.02*i,rect,k)
def graft(st,clean):
 masks=branchmat()
 region=view(TREETOP)
 source=original()[region].copy()
 x0,y0,x1,y1=TREETOP
 gy,gx=np.indices(source.shape[:2],dtype='float32')
 gy+=y0;gx+=x0
 mask=np.maximum.reduce(list(masks.values()))
 width=np.ones((4,4),'uint8')
 gate=blur(c.dilate(mask,width),.64)
 # The strip is tied at the bark. Do not weld any of its fluttering tip to
 # the roots when recovering the branch paint.
 gate*=1.-fade(gx,986.,990.)*fade(gy,811.,817.)*fade(gy,832.,825.)
 base=clean[region]
 # On the mountain slope only the thin radial strokes carry true density.
 # Restrict the opacity estimate to a compact morphology of the local line.
 red=source[:,:,2].astype('float32')
 sharp=np.maximum(c.morphologyEx(red,c.MORPH_CLOSE,np.ones((5,9),'uint8'))-red,
                 c.morphologyEx(red,c.MORPH_CLOSE,np.ones((11,5),'uint8'))-red)
 wire=fade(gy,685.,643.)
 gate*=1.-wire*(1.-fade(sharp,1.,8.))*.83
 pigment=shade(tint(source),tint(base),gate,bias=5.8)
 alpha=pigment[:,:,3].copy()
 # Split the masked painting at real forks. Use optical complements at the
 # overlap so that moving the upper branch does not punch holes in the trunk.
 for i,label in enumerate(['WestFork','Crown','EastFork','BrokenShoot','WestTwig','BentArm','Fork','Stem']):
  field=blur(c.dilate(masks[label],np.ones((6,6),'uint8')),.96)
  a=u8(alpha.astype('float32')*field) if label!='Stem' else alpha.copy()
  alpha=u8((alpha.astype('float32')-a)*255./np.maximum(1.,255.-a))
  q=pigment.copy();q[:,:,3]=a
  cel(st,label,q,13.35+i*.05,TREETOP,camera()['BareTree'])
def clumps(st,clean):
 for i,(name,x,y,w,h,k) in enumerate([('RootSnow',968,888,42,15,camera()['BareTree']),('RockA',1143,892,26,9,5.32),('RockB',1181,892,13,8,5.35)]):
  rect=(x-w-4,y-h-4,x+w+4,y+h+4)
  p=original()[view(rect)]
  v,u=np.indices(p.shape[:2],dtype='float32')
  g=fade(np.hypot((u-w-4)/w,(v-h-4)/h),1.04,.75)
  if i==0:g*=1.-fade(u+x-w-4,957.,964.)*fade(u+x-w-4,989.,984.)*fade(v+y-h-4,884.,880.)
  src=shade(tint(p),tint(clean[view(rect)]),g,bias=3.6)
  cel(st,name,src,11.74+.04*i,rect,k)
def build():
 st=stack(SURFACE)
 q=original()
 hold=cover_marks()
 clean=q.copy()
 clean[531:927]=underfill(q[531:927],hold[531:927])
 # Defocus the concealed low-frequency backing without disturbing the
 # exposed snow between the swords.
 broad=blur(clean[537:920],2.)
 z=fade(hold[537:920],.1,1.)[:,:,None]
 clean[537:920]=u8(broad*z+clean[537:920]*(1.-z))
 save(R/'OpenField.png',clean[132:948])
 blade_layers(st,clean)
 graft(st,clean)
 clumps(st,clean)
 st.dump()
 q0=tint(q)
 canvas=tint(clean)
 scene=Scene([SURFACE/'layers.json'],0,1080)
 render=under(scene,REF,canvas)
 save(R/'FieldPaint.jpg',np.vstack([v[781:910] for v in [q0,render,u8(c.absdiff(q0,render)*3.)]]))
 save(R/'TreePaint.jpg',fit(np.hstack([v[557:910,899:1066] for v in [q0,render,u8(c.absdiff(q0,render)*2.5)]]),2.4))
 print('Markers:',len(st.layers))
if __name__=='__main__':build()
