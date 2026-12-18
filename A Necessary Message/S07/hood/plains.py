"""Parallax planes of snow, ridges, shallows, markers and the defocused foreground."""
from far_fit import *
A=D/'plains'
TABLE=np.loadtxt(R/'farfit.csv',delimiter=',')
GRID=TABLE[:,1:40].reshape(-1,len(PATCH),3)
Y=np.arange(816,dtype='float32')[:,None]
X=np.arange(1920,dtype='float32')[None,:]
SIGMA={2599:10.2,2600:9.6,2601:8.7,2602:8.1,2603:5.7,2604:4.,2605:2.86,
       2606:2.23,2607:1.7,2608:1.32,2609:1.02,2610:.79,2611:.58,2612:0.}
SCHEDULE=[2599,2600,2601,2603,2604,2605,2606,2607,2608,2609,2610,2612]

def flash(img,n):
 # Silver halide response of each pigment, approximated from the pale snow,
 # blue shadows, cloud break and black sand rather than a uniform white screen.
 lift={2600:.20,2601:1.02,2603:1.,2604:.92,2605:.856,2606:.744,2607:.66,
       2608:.51,2609:.44,2610:.37,2611:.31,2612:.0}.get(n,0.)
 if lift<.001:return img
 keys=[([0,24,40,53,81,100,119,138,159,182,209,255],[0,43,66,77,114,141,173,196,220,235,240,249]),
       ([0,24,31,40,68,93,117,142,165,191,209,255],[0,36,48,58,105,143,177,203,219,232,239,247]),
       ([0,20,26,33,52,79,105,132,164,196,214,255],[0,32,38,45,88,143,182,206,225,238,244,249])]
 out=img.copy()
 x=np.arange(256)
 tab=u8(np.column_stack([x*(1.-lift)+np.interp(x,xs,ys)*lift for xs,ys in keys]))[None]
 out[:,:,:3]=c.LUT(img[:,:,:3],tab)
 return out

def shift(k,n):
 n=hold(n)
 if k=='fixed':return 0.
 if k=='sunset':return np.interp(hold(n),[2599,2607,2625,2688],[.7,.09,0.,-.12])
 if k=='tall':
  return np.interp(hold(n),
    [2599,2600,2601,2602,2603,2605,2608,2611,2614,2618,2621,2625,2630,2637,2643,2651,2658,2663,2670,2675,2682,2688],
    [263,235,212,194,176,144,106,75,58,31,15,0,-12,-21.9,-26.1,-27.3,-26.6,-29.,-37.2,-43.4,-50.5,-56.8])
 col=list(PATCH).index(k)
 if n>=CORD:return GRID[-1,col,1]+(n-CORD+1)*(GRID[-1,col,1]-GRID[-9,col,1])/8.
 if n<=2605:
  if k=='drift':return [73.,53.,46.,41.,36.,30.,26.][n-FAR]
  if k=='branch':return 1.25*shift('crossB',n)
 return float(GRID[n-FAR,col,1])

def horizon(pts):
 v=np.array(pts).reshape(-1,2)
 return np.interp(X,v[:,0],v[:,1]).astype('float32')
def boundary(pts):
 v=np.array(pts).reshape(-1,2)
 return np.interp(Y,v[:,0],v[:,1]).astype('float32')

def clear(im,gate,blurx=0.):
 # Fill the underpaint along horizontal tide or cloud streaks. Thin poles
 # and the ribbon stay on their own planes with no background-coloured rectangle.
 raw=(gate>.028).astype('uint8')
 l,t,r,b=bbox(raw,6)
 src=im[t:b,l:r]
 mask=raw[t:b,l:r]
 layer=src.copy()
 for row,m,s in zip(layer,mask,src):
  ids=np.flatnonzero(m)
  good=np.flatnonzero(m==0)
  if len(ids) and len(good)>1:
   for j in range(3):row[ids,j]=np.interp(ids,good,s[good,j])
 if blurx:layer=blur(layer,blurx)
 dst=im.copy()
 a=gate[t:b,l:r].astype('float32')
 dst[t:b,l:r]=c.blendLinear(layer,src,a,1.-a)
 return dst

class Land:
 def __init__(self):
  self.assets=[]
 def put(self,name,z,key,img,xx=0,yy=0):
  if img.shape[2]==4:
   l,t,r,b=bbox(img[:,:,3],2)
   img=img[t:b,l:r].copy();xx+=l;yy+=t
   img[img[:,:,3]==0,:3]=0
  self.assets.append((name,z,key,img,int(xx),int(yy)))
 def slice(self,name,z,key,canvas,pts,soft=2.,blurx=.32,depth=36.):
  gate=poly(pts,soft)
  src=canvas
  bg=clear(src,gate,blurx)
  l,t,r,b=bbox(gate>.002,4)
  piece=src[t:b,l:r]
  under=bg[t:b,l:r]
  diff=c.absdiff(piece,under)
  a=unit(np.max(diff,axis=2).astype('float32')/depth)
  self.put(name,z,key,cut(a,piece,under,pad=1),l,t)
  return bg
 def output(self,first=2599):
  st=stack(A,first,LAST)
  for name,z,k,img,x,y in self.assets:
   print(name,z,k,x,y,img.shape,flush=True)
   # Extend every natural edge beyond the screen so a camera move never
   # discloses the cropped edge of an ink drawing.
   h,w=img.shape[:2]
   dx=round(max(0,shift(k,2599)))+6 if x<=3 else 0
   ex=round(max(0,-shift(k,LAST)))+6 if x+w>=1917 else 0
   if dx+ex:
    img=c.copyMakeBorder(img,0,0,dx,ex,c.BORDER_REFLECT_101 if w>300 else c.BORDER_REPLICATE)
    x-=dx
   if k=='fixed' or name in ('NearVeil','GreyPaper'):keys=[2599]
   elif name in ('DeepSnow','Ripples','WaveLip','BlackEarth','UpperCloud','Ridge'):keys=[2599,2600,2601,2603,2604,2605,2606,2607,2609,2611]
   else:keys=SCHEDULE
   if first==2625:keys=[2625]
   for i,n in enumerate(keys):
    stop=keys[i+1]-1 if i+1<len(keys) else LAST
    sigma=SIGMA.get(n,0.) if i+1<len(keys) else 0.
    out=img
    pad=int(np.ceil(3*sigma)) if sigma>.1 else 0
    if pad:
     # The horizon and shore have soft alpha edges in a defocused shot.
     # Extend only the sides that meet the edge of the photographed field.
     opaque=img if img.shape[2]==4 else c.cvtColor(img,c.COLOR_BGR2BGRA)
     out=c.copyMakeBorder(opaque,pad,pad,pad,pad,c.BORDER_CONSTANT)
     if y==0:out[:pad,pad:-pad]=opaque[0:1]
     if y+h==816:out[-pad:,pad:-pad]=opaque[-1:]
     if x<0:out[:,:pad]=out[:,pad:pad+1]
     if x+opaque.shape[1]>=1920:out[:,-pad:]=out[:,-pad-1:-pad]
    scale=4 if sigma>=6 else 3 if sigma>=4 else 2 if sigma>=1.7 else 1
    if scale>1:
     if out.shape[2]==4:
      aa=out[:,:,3].astype('float32')/255.
      rgb=fit(out[:,:,:3].astype('float32')*aa[:,:,None],1/scale)
      aa=fit(aa,1/scale)
      out=np.dstack([u8(rgb/np.maximum(aa,.001)[:,:,None]),u8(aa*255.)])
     else:out=fit(out,1/scale)
    if sigma>.25:out=gaussian(out,sigma/scale)
    out=flash(out,n) if i+1<len(keys) else out
    move=[[q,x-pad+shift(k,q)+.5*(scale-1),y-pad+132+.5*(scale-1),scale,1,0] for q in range(n,stop+1)]
    st.track(name+'_'+str(n),out,z,move)
  st.dump('layers.json' if first==2599 else 'still.json')
  return st

CLOAK=[214,328,258,331,270,347,279,386,304,463,282,485,267,502,229,502,210,487,181,485,188,461,154,454,149,416,162,396,201,389,229,371]
FORK=[74,347,128,374,169,372,221,372,226,404,159,392,116,393,84,374]
POLES=[
 [975,487,977,457,991,377,992,326,1002,332,1006,366,1022,467,1016,502,1008,504,1009,565,986,567,983,500],
 [1025,475,1024,396,1034,351,1047,251,1056,253,1062,330,1085,438,1066,502,1057,566,1032,568],
 [1042,526,1067,424,1092,300,1102,264,1117,368,1117,453,1094,465,1079,435,1062,506],
 [1110,497,1125,397,1145,327,1154,340,1153,498,1123,570,1098,556]]
def draw_land():
 land=Land()
 src=frame(2625)
 src[:,0]=src[:,1];src[:,-1]=src[:,-2]
 # Remove the moving figure and banners before drawing the fixed ground, water and sky.
 m=np.maximum(poly(CLOAK,2.),poly(FORK,2.))
 clean=clear(src,m,.93)
 # Repaint hidden snow behind the small figure using a swatch of clean snow to
 # the right of her. Do not continue dark branches or the cape into the gap.
 v=np.arange(405,502)
 yp=[405,423,435,441,444,448,454,460,469,480,486,491,494,501]
 values=[[206,212,218],[203,210,215],[196,205,209],[173,183,185],[169,177,180],
         [172,182,185],[161,170,166],[157,169,167],[171,184,185],[188,200,206],
         [194,205,213],[191,205,213],[201,217,220],[191,200,206]]
 pale=np.stack([np.interp(v,yp,cols) for cols in zip(*values)],1)
 gate=m[405:502,120:317,None]*fade(Y[405:502,:,None],405.,427.)
 target=clean[405:502,120:317]
 target[:]=u8(target*(1.-gate)+gate*pale[:,None])
 m=np.maximum.reduce([poly(p,1.4) for p in POLES])
 clean=clear(clean,m,.87)
 # The visible grave crosses are separate objects with their own parallax.
 for name,z,k,pts in [
  ('LeftWood',113,'crossA',[4,379,21,377,40,402,56,407,60,423,46,428,68,472,47,472,19,419,3,416]),
  ('IvoryCross',112,'crossB',[398,404,427,406,434,387,451,388,454,408,482,412,480,429,452,428,450,484,433,483,430,426,396,423]),
  ('ThinCross',109,'crossC',[747,413,761,415,759,404,780,400,782,418,790,421,789,429,782,432,789,503,771,506,764,430,748,428]),
  ('ShortCross',112,'mast',[933,432,956,432,960,416,978,415,979,430,992,431,987,448,977,450,974,500,955,499,954,453,935,449]),
  ('BrokenCross',109,'crossC',[1182,436,1189,432,1188,398,1201,399,1214,461,1207,494,1181,499]),
  ('WideCross',117,'crossD',[1293,415,1334,429,1335,405,1358,396,1357,439,1383,450,1384,471,1350,462,1348,547,1326,549,1331,456,1297,440])]:
  clean=land.slice(name,z,k,clean,pts,1.,.65,32.)
 for name,z,k,pts in [
  ('GrassLeft',116,'branch',[49,454,81,432,109,411,129,420,146,445,153,466,180,475,126,506,58,500]),
  ('GrassNearBoot',114,'crossB',[255,495,267,473,296,443,316,393,324,411,307,452,347,429,353,458,369,488,310,496]),
  ('WhiteTwigs',115,'branch',[547,503,553,462,581,428,632,420,664,477,721,482,748,509,580,517]),
  ('Thorns',120,'crossD',[825,565,831,517,869,489,886,496,917,501,965,568,943,595,846,584])]:
  clean=land.slice(name,z,k,clean,pts,1.5,.8,25.)
 # Broad soft occlusion at the right travels much faster than the field.
 edge=boundary([0,1542,107,1542,189,1567,245,1543,303,1498,399,1484,487,1454,545,1417,617,1360,682,1396,743,1463,816,1502])
 veil=fade(X-edge,-35,46)
 backdrop=clean.copy()
 for y,row in enumerate(backdrop):
  a=clean[y,1388:1437]
  p=np.interp(y,[0,339,451,519,816],[.89,.92,.94,.89,.94])
  target=a.mean(0)
  xt=np.arange(1408,1920)
  taper=unit((xt-1408)/233.)[:,None]
  col=target*(1.-(1.-p)*taper)
  row[1408:]=u8(row[1408:]*(1.-veil[y,1408:,None])+col*veil[y,1408:,None])
 land.put('NearVeil',160,'tall',np.dstack([clean[:,1310:],u8(veil[:,1310:]*255)]),1310,0)
 clean=backdrop
 # Low-frequency blue paper under separate cloud pigments.
 sky=clean[:445]
 paper=c.resize(c.resize(sky,(16,7),interpolation=c.INTER_AREA),(1920,445),interpolation=c.INTER_CUBIC)
 paper=np.vstack([paper,np.repeat(paper[-1:],57,axis=0)])
 land.put('GreyPaper',2,'fixed',paper)
 lower=horizon([0,331,239,323,398,349,543,340,779,324,991,310,1152,316,1389,302,1600,310,1920,321])
 ridge=fade(Y[:445]-lower,-31,28)
 # Upper cloud silvering and the stormy mountain ridge have different speeds.
 land.put('UpperCloud',6,'sunset',np.dstack([sky,u8((1.-fade(Y[:445]-lower,34.,56.))*255)]))
 land.put('Ridge',10,'ridge',np.dstack([sky,u8(ridge*255)]))
 # The dark shore extends underneath the snow tongues on the left.
 water=clean[444:602].copy()
 snowpath=boundary([444,500,449,530,459,575,470,650,479,703,488,632,502,566,514,471,526,538,535,416,546,166,555,72,602,30])
 snowkey=fade(snowpath-X,-9,9)
 for j,row in enumerate(water):
  y=j+444
  x=int(snowpath[y,0])
  a=np.repeat(row[x+27:x+81].mean(0,keepdims=True),x+21,axis=0)
  row[:x+21]=u8(a*.53+row[:x+21]*.47)
 land.put('RippleBed',16,'crossC',water,0,444)
 # Wet dark sediment below; its reflections slide less quickly than the sand lip.
 beach=clean[526:].copy()
 lip=boundary([526,451,538,303,548,213,561,252,575,339,590,369,604,219,622,259,637,161,648,124,662,201,674,322,689,465,706,86,723,29,756,223,780,198,816,341])
 for j,row in enumerate(beach):
  x=int(lip[j+526,0])
  sample=row[min(1676,x+90):min(1842,x+172)].mean(0)
  row[:x+15]=u8(.17*row[:x+15]+.83*sample)
 land.put('BlackEarth',20,'drift',beach,0,526)
 # The partially submerged shelf sits on top of the water, behind the snow.
 band=horizon([0,543,251,543,444,542,684,544,795,556,971,537,1188,526,1572,547,1920,538])
 ripple=1.-fade(Y-band,-9,15)
 ripple[:444]=0
 ripple*=fade(X-snowpath,-25,-5)
 land.put('Ripples',25,'crossD',np.dstack([clean[444:590],u8(255*ripple[444:590])]),0,444)
 foreground=fade(lip-X,-44,-14)*fade(Y,522.,533.)
 land.put('DeepSnow',27,'drift',np.dstack([clean[526:,:660],u8(foreground[526:,:660]*255)]),0,526)
 upper=fade(snowpath-X,-27,2)*(1.-fade(Y,541.,560.))
 upper[:444]=0
 land.put('WhiteBank',28,'branch',np.dstack([clean[444:572,:798],u8(upper[444:572,:798]*255)]),0,444)
 # A thin pink reflection along the black tongue is kept at the nearer depth.
 line=poly([148,540,363,527,563,519,761,542,696,569,395,584,245,562],5.)
 land.put('WaveLip',31,'foam',np.dstack([clean[484:626,95:873],u8(line[484:626,95:873]*255)]),95,484)
 return land
if __name__=='__main__':
 draw_land().output(2625 if 'test' in sys.argv else FAR)
