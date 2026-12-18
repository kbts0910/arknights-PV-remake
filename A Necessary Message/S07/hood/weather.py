"""A few airborne points near the lens and the warm rim at the hard cut."""
from plains import *
A=D/'weather'
def dust(st):
 for n,b in active(t for t in range(NEAR,FAR) if hold(t)==t):
  for l,r,family in [(4,499,'SnowLeft'),(1392,1916,'SnowRight')]:
   g=b[6:405,l:r,1]
   wiped=c.morphologyEx(g,c.MORPH_OPEN,c.getStructuringElement(c.MORPH_ELLIPSE,(17,17)))
   light=c.subtract(g,wiped).astype('float32')
   count,parts,boxes,_=c.connectedComponentsWithStats((light>=7).astype('uint8'))
   selected=np.zeros(count,np.uint8)
   for i,(x,y,w,h,area) in enumerate(boxes):
    if i and 7<area<520 and 2<w<26 and 2<h<34 and light[y:y+h,x:x+w].max()>10:selected[i]=1
   if not np.any(selected):continue
   mask=blur(c.dilate(selected[parts],None).astype('float32'),.83)
   # Pearl colour, with measured dimensions and density.
   a=unit((light-1.)/np.maximum(14.,251.-wiped))*mask
   img=np.zeros((*g.shape,4),'uint8')
   img[:,:,:3]=[251,251,249];img[:,:,3]=u8(a*255)
   stamp(st,family+'_'+str(n),img,20,n,n+int(n+1 in HOLDS),l,6)
def flare(st):
 scene=Scene([D/'plains/layers.json',D/'halo/layers.json'])
 for n,ref in active(t for t in range(2599,2618) if hold(t)==t):
  s=SIGMA.get(n,.3)
  paper=scene.render(n)
  if n<=2609:
   # Give the surface reflections the same focal softness as the cloud edge.
   water=paper[382:652,1376:]
   x=X[:,1376:];y=Y[382:652]
   gate=fade(x,1382.,1560.)*fade(y,391.,454.)*fade(y,625.,547.)
   st.still('SoftGlint_'+str(n),np.dstack([blur(water,s),u8(gate*255)]),185,n,n,1376,514)
  if n==2599:continue
  # The right-hand amber rim turns on after the dark cut. Estimate a sparse
  # light field around the moving foreground, leaving its texture underneath.
  x0=1320
  t=ref[:416,x0:]
  b=paper[:416,x0:]
  sample=lambda im:c.resize(im,(24,18),interpolation=c.INTER_AREA).astype('float32')
  delta=sample(t)-sample(b)
  origin=blur(sample(b),.55)
  delta=blur(delta,.54)
  weight=np.maximum(0.,delta)/np.maximum(8.,255.-origin)+np.maximum(0.,-delta)/np.maximum(8.,origin)
  alpha=unit(np.max(weight,axis=2)*1.06)
  tint=origin+delta/np.maximum(alpha[:,:,None],.012)
  col=c.resize(tint,(600,416),interpolation=c.INTER_CUBIC)
  a=c.resize(alpha,(600,416),interpolation=c.INTER_CUBIC)
  xx=X[:,x0:];yy=Y[:416]
  centre=1574.+shift('tall',n)
  def pool(u,v,w,h):
   return np.exp(-((xx-u)/w)**2-((yy-v)/h)**2)
  gate=unit(pool(centre,40.,125.,114.)+pool(centre-41.,242.,188.,132.)+pool(centre+110.,227.,105.,126.))
  gate*=fade(xx,1322.,1440.)*fade(yy,411.,343.)
  img=np.dstack([u8(col),u8(a*gate*255.)])
  stamp(st,'AmberRim_'+str(n),img,186,n,n+int(n+1 in HOLDS),1320,0)
def paint():
 st=stack(A)
 dust(st);print('Snow',len(st.layers),flush=True)
 flare(st);print('Total',len(st.layers),flush=True)
 st.dump()
if __name__=='__main__':paint()
