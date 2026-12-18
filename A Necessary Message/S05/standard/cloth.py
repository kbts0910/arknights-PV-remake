"""Hand-keyed wind envelope, red woven field and separate wing-shaped mark."""
from isolate import *
LOOM=D/'linen'
YY,XX=np.indices((816,1920),dtype='float32')
# Upper edge by distance from the brass hook. Each knot is measured in active
# shot coordinates and interpolated in cloth time, accounting for held frames.
WEFT=[
 [1823,243,337,471,639,805,909,991],
 [1831,248,328,458,624,804,887,984],
 [1840,257,342,476,604,738,854,976],
 [1846,255,319,407,533,664,822,907],
 [1850,247,281,354,428,526,645,754],
 [1854,242,256,287,328,388,459,545],
 [1857,241,239,240,257,274,328,397],
 [1860,240,224,201,179,155,169,227],
 [1862,239,219,182,138,90,62,129],
 [1867,239,208,158,107,73,47,85],
 [1876,241,202,137,79,35,11,39],
 [1883,243,197,124,54,13,-21,20],
 [1890,248,199,122,47,-18,-34,12],
 [1894,258,205,131,57,-19,-36,7],
 [1896,271,215,141,63,-11,-28,20],
 [1897,311,254,182,103,28,-6,55]]
STATIONS=[0,158,376,597,824,1066,1380]
# Shape of the dark wing and gold reflection, separate from the red art.
# Every row is a contour in local cloth space, anchored visually to the wind.
MOTIF=[
 [1853,(601,433),(749,473),(847,512),(957,565),(1056,629),(1189,699),(1231,747),(1060,735),(977,678),(899,634),(828,589),(757,548),(693,494)],
 [1858,(580,377),(733,403),(809,431),(966,454),(1095,511),(1186,553),(1230,618),(1160,694),(1146,649),(977,580),(901,573),(804,506),(735,475)],
 [1862,(550,310),(673,321),(810,284),(989,302),(1138,362),(1210,430),(1254,480),(1149,586),(1028,517),(903,468),(868,435),(735,399),(646,365)],
 [1869,(531,278),(620,299),(772,272),(960,247),(1121,296),(1207,389),(1268,443),(1148,572),(998,518),(889,475),(866,445),(731,392),(615,352)],
 [1877,(508,245),(626,267),(747,259),(935,223),(1111,242),(1236,290),(1268,375),(1149,548),(1006,502),(907,458),(825,408),(732,363),(597,318)],
 [1885,(500,209),(611,235),(760,240),(923,160),(1110,175),(1244,218),(1275,332),(1140,491),(975,448),(881,413),(849,365),(716,341),(589,289)],
 [1892,(493,204),(597,217),(749,210),(927,137),(1116,118),(1226,178),(1266,304),(1148,442),(995,422),(901,407),(841,367),(704,333),(589,267)],
 [1897,(481,226),(558,221),(712,207),(882,121),(1071,102),(1203,140),(1259,271),(1135,413),(982,421),(878,382),(843,351),(692,316),(581,279)]]
def schedule(n,rows):
 ordered=[q[0] for q in rows]
 j=int(np.searchsorted(ordered,n,side='right'))
 if j==0:return np.float32(rows[0][1:])
 if j==len(rows):return np.float32(rows[-1][1:])
 q=(n-ordered[j-1])/(ordered[j]-ordered[j-1])
 return (1.-q)*np.float32(rows[j-1][1:])+q*np.float32(rows[j][1:])
def cutshape(n):
 x,angle=readpole(n)
 knots=schedule(n,WEFT)
 pole=XX-(x+np.tan(angle)*(YY-250.))
 x0=x+np.tan(angle)*(knots[0]-250.)
 upper=np.interp(XX[0]-x0,STATIONS,knots).astype('float32')
 rise=unit((YY+70.-upper[None,:])/40.)
 behind=unit((pole-9.)/4.)*unit((XX-x0+17.)/16.)
 behind*=unit((YY-upper[None,:]+24.)/12.+unit((pole-41.)/31.))
 behind*=unit((pole-11.)/4.)+unit((12.-pole)/4.)*unit((YY-upper[None,:]+11.)/13.)*unit((upper[None,:]+37.-YY)/15.)
 if n<=1858:
  cap=np.interp(n,[1823,1845,1850,1854,1858],[756,821,911,1410,1520])
 else:cap=1490.
 trail=unit((cap+118-XX)/130.)
 return rise*unit(behind)*trail
def plate(img,m):
 a=np.maximum(0.,np.minimum(1.,m))
 rgba=np.zeros((*a.shape,4),'uint8')
 rgba[:,:,:3]=u8(8.+(img.astype('float32')-8.)/np.maximum(a[:,:,None],.08))
 rgba[:,:,3]=u8(a*255)
 rgba[rgba[:,:,3]<4]=0
 return rgba
def woodcut(n,clean):
 # Keep the line of the warm grain but withhold the blue fire and thin pole.
 shape=cutshape(n)
 b,g,r=c.split(clean.astype('float32'))
 saturation=np.maximum(0,r-b)
 visible=unit((r-10.)/24.)*unit((saturation+3.)/12.)
 if n<=1848:visible=unit((r-8.8)/20.)*unit((saturation+1.)/7.)
 # Neutral flecks of the displaced fire must stay on their own sheet.
 linen=visible*shape
 # Remove surviving pale deposits near the inside of the north rim.
 if n>=1860:
  focus=unit((YY-108.)/65.)
  linen*=1.-unit((b-85.)/58.)*(1.-focus)
 else:
  linen*=1.-unit((b-64.)/51.)*unit((63.-saturation)/32.)
 return linen
def mark(n,clean,base):
 if n<1853:return None,None
 # Dark design ink and raised amber share a mask. Preserve the deep black
 # of the crest over the vermilion even where exposure approaches zero.
 hull=schedule(n,MOTIF)
 offset=np.array([(-18,-4),(-11,-13),(-9,-23),(0,-20),(0,-17),(10,-15),(15,-8),(18,21),(4,37),(0,50),(-14,50),(-19,50),(-22,19)],'float32')
 hull+=offset*unit((n-1855)/5.)
 x,y,w,h=c.boundingRect(hull)
 l=x-21;r=x+w+21;t=y-21;b=min(816,y+h+23)
 local=np.s_[t:b,l:r]
 shape=np.zeros((b-t,r-l),'uint8')
 c.fillPoly(shape,[np.rint(hull-[l,t]).astype('int32')],255)
 shape=c.GaussianBlur(shape.astype('float32')/255.,(0,0),5.6)
 show=np.interp(n,[1853,1856,1859,1863],[.68,.79,.93,1.])
 m=shape*show
 # Weave the concealed crimson fibres using pigment from the lower fold.
 rgb=clean[local].astype('float32')
 u,v=XX[local],YY[local]
 lower=hull[[0,12,11,10,9,8,7,6]]
 edge=np.interp(u[0],lower[:,0],lower[:,1]).astype('float32')
 map_y=edge[None,:]*1.67-v*.67+13.
 map_x=u-.12*(map_y-v)
 backing=c.remap(clean,map_x,map_y,c.INTER_LINEAR,borderMode=c.BORDER_REFLECT_101).astype('float32')
 # Re-light and extend the diagonal threads under the missing pigment.
 light=c.resize(c.resize(rgb[:,:,2],(13,9),interpolation=c.INTER_AREA),(r-l,b-t),interpolation=c.INTER_CUBIC)
 weight=.43+.19*unit((u-780.)/370.)
 red=backing[:,:,2]*(1.-weight)+light*weight
 weave=np.sin(.94*u-.48*v)*np.sin(.43*u+.82*v)
 red=red*(.87+.086*weave)
 backing=np.stack([red*.283+5.,red*.32+6.,red],axis=2)
 alpha=shape*shape*show
 # Use the observed colour in the feathered boundary. A firm
 # centre remains editable from the original painted wing.
 only=rgb+(backing-rgb)*alpha[:,:,None]
 base[local]=np.maximum(base[local],m*unit((rgb[:,:,2]-8.)/54.))
 tex=np.dstack([u8(rgb),u8(255*m)])
 tex[tex[:,:,3]<3]=0
 clean[local]=u8(only)
 return tex,(l,t)
def studies():
 ids=[1833,1846,1854,1859,1863,1868,1877,1885,1893,1897]
 rows=[]
 home=read(R/'perimeter.png').astype('float32')/255.
 for n,b in active(ids):
  clean,flame=isolate(n,b,home)
  a=woodcut(n,clean)
  symbol,origin=mark(n,clean,a)
  tex=plate(clean,a)
  ground=u8(8.+(tex[:,:,:3].astype('float32')-8.)*tex[:,:,3:]/255.)
  sigil=np.full((816,968,3),8,'uint8')
  if symbol is not None:
   left,top=origin;left-=430
   sigil[top:top+symbol.shape[0],left:left+symbol.shape[1]]=u8(8.+(symbol[:,:,:3].astype('float32')-8)*symbol[:,:,3:]/255.)
  tile=np.hstack([fit(ground[:,:1578],.38),fit(sigil,.38)])
  c.putText(tile,str(n),(10,23),0,.65,(120,178,249),1,c.LINE_AA)
  rows.append(tile)
  if len(rows)==5:
   save(R/('Weave'+str(n)+'.jpg'),np.vstack(rows));rows=[]
if __name__=='__main__':studies()
