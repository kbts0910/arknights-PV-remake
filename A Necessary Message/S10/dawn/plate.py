"""Build a canonical engraving. Every letter, word and scroll has a local mask.
Working coordinates are registered to F3699. Projection into a movie frame
uses the moving affine transform recorded separately from the plate."""
from .exposure import *
from scipy.ndimage import gaussian_filter,maximum_filter,minimum_filter
FORMS=D/'relief';FORMS.mkdir(exist_ok=True)
X0=350;W=1224;H=816
R=np.s_[:,X0:X0+W]
def matrices():
 a=np.loadtxt(Q/'fits.csv',delimiter=',')
 res={}
 for n in exposures(3685,3912):
  item=a[a[:,0]==max(n,3686)][0]
  m=item[8:].reshape(2,3)
  if n<=3688:
   m=start(n)
   m[:,2]+=[2.,.2]
  if n>=3905:
   q=unit((n-3904)/7.)
   m[:,:2]=(1.-q)*m[:,:2]+q*start(n)[:,:2]
   m[:,2]=(1.-q)*m[:,2]+q*start(n)[:,2]
  res[str(n)]=np.round(m,7).tolist()
  if repeat(n)>n:res[str(n+1)]=res[str(n)]
 (D/'registration.json').write_text(json.dumps(res,indent=1),encoding='utf8')
@lru_cache(1)
def registration():return json.loads((D/'registration.json').read_text())
def index(n):return np.array(registration()[str(n)],np.float32)
def aligned(q,n):
 M=index(n)
 M[:,2]+=M[:,0]*X0
 return c.warpAffine(q,M,(W,H),flags=c.WARP_INVERSE_MAP|c.INTER_LINEAR,borderMode=c.BORDER_REPLICATE)
def project(q,n,extent=(1920,816),position=None):
 M=index(n)
 M[:,2]+=M[:,0]*X0
 if position is not None:M[:,2]-=np.array(position)
 return c.warpAffine(q,M,extent,flags=c.INTER_LINEAR,borderMode=c.BORDER_CONSTANT)
def letters():
 # Sample the white printing and vermilion printing independently.
 # The finer flames are retained from the red pass when the mask is solid.
 white=np.stack([aligned(ink(n),n) for n in range(3691,3707)])
 negative=np.stack([aligned(ink(n),n) for n in [3743,3756,3768,3782,3791,3801,3810,3818,3823,3833,3844,3852,3865,3872]])
 base=white[8]
 a0=np.quantile(white,.72,axis=0).astype('float32')
 b=np.quantile(negative,.61,axis=0).astype('float32')
 # Mask the alphabet centre against shadows crossing behind the lettering.
 ext=c.dilate(unit(a0+base+b*.1),c.getStructuringElement(c.MORPH_ELLIPSE,(29,29)))
 ext=unit((ext-.215)/.33)
 bb=unit((b-.095)*1.35)
 A=c.GaussianBlur(unit(base*.41+a0*.18+bb*.41*ext),(3,3),.48)
 # Sharpen connected parts of the solid face and preserve the fine hatch.
 g=c.GaussianBlur(A,(0,0),1.)
 A=unit(1.28*A-.28*g)
 y,x=np.indices((H,W),np.int16);x+=X0
 hot=(x>531)&(x<1390)&(y>=240)&(y<583)
 gloss=unit(.57*base+.28*a0+.15*bb)
 close=unit((gloss-.105)/.70)
 colour=unit((.66*bb+.14*a0+.20*base)*1.26-.055)*ext
 alpha=np.where(hot,close,colour)
 # Dust outside the bounding crest and below the text is not engraving.
 alpha[:,:(401-X0)]=0;alpha[:,(1523-X0):]=0
 for field in [alpha,A]:
  field[(y<4)|(y>=812)]*=.21
  q=c.connectedComponentsWithStats((field>.090).astype('uint8'))
  area=q[2][:,c.CC_STAT_AREA]
  field[area[q[1]]<7]=0
 save(FORMS/'cut.png',u8(alpha*255.))
 save(FORMS/'warm.png',u8(A*255.))
 save(FORMS/'night.png',u8(unit(.76*base+.24*a0)*255.))
 save(FORMS/'day.png',u8(colour*255.))
 # The two hairlines of the N are independent in the engraving.
 coords={
 'E':[(520,233),(851,233),(873,278),(873,538),(834,580),(530,580)],
 'N':[(855,228),(1051,228),(1050,580),(866,580),(870,504),(872,294)],
 'D':[(1051,238),(1389,238),(1389,579),(1051,579)],
 'She':[(767,157),(914,157),(914,211),(805,231),(767,216)],
 'Put':[(931,153),(1039,153),(1039,217),(931,217)],
 'An':[(1072,149),(1151,149),(1151,210),(1072,222)],
 'To':[(748,603),(851,603),(851,671),(748,671)],
 'The':[(895,604),(997,604),(997,683),(895,683)],
 'Fight':[(1012,605),(1165,605),(1165,686),(1012,686)]}
 ids=np.zeros(alpha.shape,np.uint8)
 name_list=['UpperWest','UpperEast','LowerWest','LowerEast',*coords]
 ids[:]=1+(y>=410)*2+(x>=962)
 for i,tag in enumerate(coords,5):
  p=np.array(coords[tag],np.int32);p[:,0]-=X0
  c.fillPoly(ids,[p],i)
 # No line is doubled where the floral engraving overlaps a glyph.
 parts={}
 paint=np.random.default_rng(13).integers(60,252,size=(16,3)).astype(np.uint8)
 for j,key in enumerate(name_list,1):
  p=u8(alpha*(ids==j)*255.)
  x,y,w,h=c.boundingRect(p)
  if w==0:continue
  save(FORMS/(key+'.png'),p[y:y+h,x:x+w])
  parts[key]=[x,y,w,h]
 (FORMS/'parts.json').write_text(json.dumps(parts,indent=1))
 save(FORMS/'groups.png',ids)
 save(Q/'registered.jpg',u8(paint[ids]*alpha[:,:,None]))
 save(Q/'hotplate.jpg',u8(np.vstack([colour,alpha])*255.))
 print(parts,flush=True)
@lru_cache(None)
def block(kind='cut'):return read(FORMS/(kind+'.png')).astype('float32')/255.
@lru_cache(1)
def map_():return read(FORMS/'groups.png')
def avoid(n,w=7):
 a=project(block(),n)
 mask=(a>.095).astype(np.uint8)
 if not w:return mask
 return c.dilate(mask,c.getStructuringElement(c.MORPH_ELLIPSE,(2*w+1,2*w+1)))
def samplecheck():
 for n in [3699,3712,3768,3801,3839,3857,3880]:
  im=frame(n).copy()
  g=avoid(n,4)
  im[g>0]=[57,57,57]
  save(Q/f'by_{n}.jpg',im)
if __name__=='__main__':matrices();letters();samplecheck()
