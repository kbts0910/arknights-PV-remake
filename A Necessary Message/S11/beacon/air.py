"""Torch-driven light scatter and two independent schools of flying embers."""
from stage import *
def glow(j):return place(j,'air')
def atmosphere(pic,sky,occ):
 # Subsample trimmed open sky. 24-pixel cells collect scatter only.
 sl=np.s_[2::4,2::4]
 s=sky[sl].astype('float32')
 d=pic[sl]-s
 w=fade(np.max(np.abs(d),axis=2),42.,16.)*np.float32(occ[sl]<.01)
 w[:1]=0
 w[-1:]=0
 def grid(a):return c.resize(a,(80,34),interpolation=c.INTER_AREA)
 weights=grid(w);colour=grid(d*w[:,:,None]);q=grid(s)
 delta=np.zeros_like(colour)
 for sx,sy in [(8.,5.),(2.6,1.9),(.9,.65)]:
  def haze(arr):return c.GaussianBlur(arr,(0,0),sx,sigmaY=sy,borderType=c.BORDER_REPLICATE)
  t=haze(weights)
  signal=haze(colour)/np.maximum(.01,t)[:,:,None]
  v=fade(t,.025,.35)[:,:,None]
  delta=delta*(1.-v)+signal*v
 a=np.maximum(np.max(np.abs(delta),axis=2)/124.,np.max(np.maximum(delta/(256.-q),-delta/(q+1.)),axis=2))
 a=np.minimum(.26,a)
 a[a<.004]=0
 rgba=np.dstack([u8(q+delta/np.maximum(.004,a)[:,:,None]),u8(255*a)])
 return c.copyMakeBorder(rgba,1,1,1,1,c.BORDER_REPLICATE)
def portions(pic,sky,occ,j):
 x,y,w,h=(537,0,1080,534) if j==0 else (697,0,864,345)
 sl=np.s_[y:y+h,x:x+w]
 p=pic[sl];q=sky[sl]
 d=p.astype('float32')-q
 # A particle must have a resolved highlight or a crisp dark tip.
 # Preserve the paired wings as one turning stroke.
 a=p[:,:,1];r=p[:,:,2]
 hp=a.astype('float32')-blur(a,3.7)
 rp=r.astype('float32')-blur(r,3.7)
 good=occ[sl]<.02
 mark=(np.maximum(np.abs(hp),np.abs(rp)*.74)>9.)&(np.maximum(np.abs(d[:,:,1]),np.abs(d[:,:,2])*.78)>9.)&good
 mark[:2]=False
 m=c.dilate(mark.astype('uint8'),np.ones((3,3),'uint8'))
 k,labels,stats,centres=c.connectedComponentsWithStats(m)
 size=stats[:,4]
 brightness=np.zeros(k,'float32')
 np.maximum.at(brightness,labels, np.maximum(hp,d[:,:,1]*.8))
 valid=(size>=16)&(size<620)
 valid[0]=False
 gold=valid&(brightness>=37.)
 for tag,ids in [('Soot',valid&(~gold)),('Wings',gold)]:
  if not np.any(ids):continue
  gates=ids[labels].astype('float32')
  pen=blur(c.dilate(gates,np.ones((5,5),'uint8')),1.)*good
  brush=mattecut(p,q,pen,4.,.011)
  yield tag,brush,x,y,int(ids.sum())
def air(j,subset=None):
 st=stack(glow(j),*extent(j))
 basescene=Scene([place(j,'ceiling')/'layers.json'])
 rig=Rig(j)
 first,last=extent(j);a,b=clean(j)
 speeds=[{'Wings':(.015,-1.445),'Soot':(-.064,-1.203)},{'Wings':(-.053,-.978),'Soot':(-.034,-.865)}]
 rows=[]
 for n,end,pic in shots(rig,1,subset):
  sky=basescene.render(n)
  occ=np.maximum(rig.bronze(n),rig.curb(n))
  occ=c.dilate(occ,np.ones((13,13),'uint8'))
  glowpaint=atmosphere(pic,sky,occ)
  st.still(kind(j)+'Halo_'+str(n),glowpaint,13,n,end,-12.5,119.5,1.,24.)
  if n<a or n>b:continue
  draw(sky,glowpaint,[-12.5,119.5-256.,24.,1.,0.])
  samples=[]
  for tag,im,x,y,count in portions(pic,sky,occ,j):
   l,t,r,d=bbox(im[:,:,3],2)
   if l>=r or t>=d:continue
   piece=im[t:d,l:r]
   vx,vy=speeds[j][tag]
   poses=[]
   for k in sorted(set([first if n==a else n,n,end,last if n==b else end])):
    delta=k-n if k<n or k>end else 0
    poses.append([k,x+l+delta*vx,y+t+delta*vy+132,1.,1.,0.])
   st.track(kind(j)+tag+'_'+str(n),piece,16 if tag=='Soot' else 18,poses)
   samples.append(count)
  rows.append([n]+samples)
  if n%10==0:print('air',n,samples,flush=True)
 st.dump()
 (R/('ash%d.csv'%j)).write_text('frame,soot,wings\n'+'\n'.join(','.join(map(str,row)) for row in rows),encoding='utf8')
def examine(j):
 air=Scene([glow(j)/'layers.json'])
 sky=Scene([place(j,'ceiling')/'layers.json'])
 rig=Rig(j)
 a,b=clean(j)
 shots=[]
 area=np.s_[:369,707:1379] if not j else np.s_[:262,807:1479]
 for n,pic in frames([a,(a+REF[j])//2,REF[j],(b+REF[j])//2,b]):
  out=sky.render(n);under(air,n,out)
  occ=c.dilate(np.maximum(rig.bronze(n),rig.curb(n)),np.ones((13,13),'uint8'))
  diff=c.absdiff(pic,out)[area]
  valid=occ[area]<.02
  print('sky + light',n,np.round(diff[valid].mean(0),3),np.percentile(diff[:,:,1][valid],[90.,99.,99.98]),flush=True)
  src=pic[area].copy();res=out[area].copy()
  src[~valid]=[12,12,12];res[~valid]=[12,12,12]
  shots.append(np.hstack([src,res]))
 save(R/('Flight%d.jpg'%j),np.vstack(shots))
if __name__=='__main__':
 for j in (0,1):
  air(j);examine(j)
