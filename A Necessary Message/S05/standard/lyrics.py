"""Independent letterpress trails and displaced optical imperfections."""
from impressions import *
from shared_type import make
TRAIL=D/'type'/'trail'
DATA=np.loadtxt(R/'sky.csv',delimiter=',')
SKY=[read(TYPE/f) for f in ('SkyThe.png','SkyWord.png')]
CAP=read(TYPE/'SkyCaption.png')
def pose(n,j):
 y=DATA[min(hold(n),1801)-1716]
 x,v=y[j*3+1:j*3+3]
 if n>1801:v+=.26*(hold(n)-1801)
 return (96 if not j else 1048)+x,v
def luma(n,t,data):
 return np.array([np.interp(n,t,v) for v in zip(*data)])
def tint(n,j):
 pp=[
 [(35,28,24),(38,30,27),(38,30,27),(34,27,25),(25,21,20),(18,16,16),(12,11,11)],
 [(24,21,20),(25,21,20),(22,19,18),(20,17,17),(15,13,14),(12,11,11),(9,9,9)],
 [(48,36,32),(52,39,32),(47,36,32),(40,32,28),(31,25,23),(23,19,18),(14,12,12)],
 [(40,32,29),(40,32,29),(42,33,29),(33,26,24),(26,21,20),(20,17,16),(12,11,11)],
 [(35,29,27),(35,29,27),(32,27,25),(28,23,22),(23,18,18),(17,13,13),(12,10,10)]]
 return luma(hold(n),[1716,1738,1766,1778,1787,1795,1802],pp[j])
def shape(n,j,a,b):
 x,y=pose(n,j)
 ox,oy=round(x),round(y)
 glyph=SKY[j][:,:,3].astype('float32')/255.
 h,w=glyph.shape
 q=min(h,948-oy)
 box=np.s_[oy:oy+q,ox:ox+w]
 ink=tint(n,j)
 base=c.warpAffine(glyph,np.float32([[1,0,x-ox],[0,1,y-oy]]),(w,h))
 contrast=np.linalg.norm(a[box]-ink,axis=2)
 measured=pressure(a[box],b[box],ink)
 halo=c.dilate(base,np.ones((13,13),'uint8'))
 ratio=unit((contrast-24.)/76.)*unit((1799-n)/10.)*(.53 if j==0 else .88)
 target=unit((measured-.035)*1.067)*halo[:q]
 base[:q]=ratio*target+(1.-ratio)*base[:q]
 return make(ink,base),ox,oy
def clean(a,lowest,shrink):
 pick=np.uint8(a>.422)
 good,lab,stats,_=c.connectedComponentsWithStats(pick)
 idx=np.array([False]+[stats[k,4]>=lowest or (stats[k,3]>14 and stats[k,4]>10) for k in range(1,good)])
 hard=idx[lab].astype('uint8')
 box=c.dilate(hard,np.ones((9,9),'uint8'))
 im=unit((a-.094)*1.19)*box
 if shrink:im*=unit((c.GaussianBlur(im,(5,5),.9)-.062)*7.)
 return im
def upper_cel(n,j,a,b):
 # Restrict pressure to the measured advance of each letter.
 intervals=[
 {1727:(286,475),1728:(249,464),1729:(246,422),1730:(209,367),1731:(39,600),1732:(56,589),
  1733:(51,501),1735:(139,389),1736:(99,413)},
 {1745:(1271,1512),1746:(1078,1528),1747:(1004,1515),1748:(868,1324),1749:(863,1219),
  1750:(930,1188),1751:(850,1515),1752:(845,1539),1753:(905,1493),1754:(945,1398)}]
 left,right=intervals[j].get(hold(n),(94,434) if not j else (921,1387))
 top=397 if n<1741 else 406
 bottom=642
 box=np.s_[top:bottom,left:right]
 base=a[box].copy()
 ref=b[box]
 ink=tint(n,j+2)
 # Remove the independent caption first. Reuse it over the travelling title.
 if j==1:
  x0=max(left,1248);x1=min(right,1248+346)
  if x1>x0:
   window=np.s_[507-top:579-top,x0-left:x1-left]
   mask=CAP[:,x0-1248:x1-1248,3:]/255.
   base[window]=u8(base[window]*(1-mask)+tint(n,4)*mask)
 a=pressure(base,ref,ink)
 # Preserve the small combs of the moving type and reject isolated paper noise.
 grain=n in (1728,1729,1732,1733,1735,1748,1749,1750,1751,1753,1754)
 shape=clean(a,18 if grain else 44,not grain)
 if grain:
  near=c.dilate(np.uint8(shape>.3),np.ones((19,21),'uint8'))
  shape=np.maximum(shape,near*unit((a-.48)*1.85))
 # Darkening is local to the liquid trail, especially on the steep downstrokes.
 pure=c.erode(np.uint8(shape>.82),np.ones((5,5),'uint8'))
 est=np.float32(ink)+np.clip(ref-ink,-13.,12.)*c.GaussianBlur(pure.astype('float32'),(7,7),1.8)[:,:,None]
 smudge=np.any(shape>.3)
 if not smudge:print('Empty layer',n,j,flush=True)
 return rgba(est,shape),left,top
def write(st,label,tex,z,t,end,x,y):
 path=save(TRAIL/(label+'.png'),tex)
 st.still(label,path,z,t,end,x,y)
def assemble():
 st=Stack(D,BEGIN,END,0,(1920,1080))
 sc=Scene([D/'illumination.json'],origin=0,h=1080,bg=8)
 for n,b in grab(range(1716,1803),False):
  if n in HOLDS:continue
  a=sc.render(n)
  holdend=n+1 if n+1 in HOLDS else n
  end=1813 if n==1802 else holdend
  for j in range(2):
   if n==1716:
    name=['SkyThe','SkyWord'][j]
    st.still(name,TYPE/(name+'.png'),75+j,1716,1716,96 if j==0 else 1048,690)
   elif 1717<n<1790 and n%2 and holdend==n and n-1 not in HOLDS:
    # Follow the underlying keyframes between successive pressure samples.
    pass
   else:
    tex,x,y=shape(n,j,a,b)
    label=('TheLower','SkyLower')[j]+str(n)
    path=save(TRAIL/(label+'.png'),tex)
    stop=holdend
    if n<1789 and n%2==0 and n+1 not in HOLDS and n+2 not in HOLDS:stop=n+1
    if n==1802:stop=end
    p,q=pose(n,j)
    st.track(label,path,75+j,[[t,x+pose(t,j)[0]-p,y+pose(t,j)[1]-q,1.,1.,0.] for t in range(n,stop+1)])
   if n>=[1727,1745][j]:
    pic,x,y=upper_cel(n,j,a,b)
    write(st,('AllInk','EvilInk')[j]+str(n),pic,92+j,n,end,x,y)
  if n%10==0:print(n,'impressions',len(st.layers),flush=True)
 # Caption and both large words remain independently editable.
 for i,(left,right) in enumerate([(1716,1770),(1771,1781),(1782,1789),(1790,1796),(1797,1813)]):
  ink=TYPE/'SkyCaption.png' if i==0 else make(tint((left+right)//2,4),CAP[:,:,3]/255.,1.6)
  st.still('CallOut'+str(i),ink,85,left,right,1248,507)
 st.dump('inscription.json')
if __name__=='__main__':assemble()
