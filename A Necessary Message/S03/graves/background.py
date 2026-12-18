"""Multiplane storm, frost, barbed fencing and distant markers."""
from stage import *
from type_ground import polygon
def cloud(st):
 # The broad tonal grid is in canonical camera coordinates. Fill the black
 # areas behind the flagstaff and the foreground lettering with painted cloud.
 rng=np.random.default_rng(2012)
 shape=(925,2250)
 x,y=coords(shape);x-=130;y-=77
 tones=np.array([
  [48,50,52,54,52,51,52,56,61,60,60],
  [52,53,54,53,51,49,51,54,58,58,55],
  [50,51,52,53,54,51,54,57,55,55,52],
  [48,49,50,52,54,55,56,57,56,56,54],
  [46,50,52,55,55,61,64,55,54,54,54],
  [48,51,55,55,54,54,58,58,58,54,54],
  [52,56,56,55,57,57,61,64,65,62,60],
  [58,59,57,57,59,61,63,66,67,68,67],
  [62,62,61,63,64,63,65,67,69,70,70],
  [62,63,63,64,63,63,64,69,71,71,72]],np.float32)
 w=field(shape,101,54,rng)
 z=field(shape,43,21,rng)
 fine=field(shape,14,10,rng)
 surface=field(shape,5,6,rng)
 noise=field(shape,1,None,rng)
 value=c.remap(tones,(x+18*w+6*z)/192.,(y+13.*w+6.*z)/74.,c.INTER_CUBIC,borderMode=c.BORDER_REPLICATE)
 value+=.93*w+.72*z+.47*fine+.34*surface+.53*noise
 value+=6.*np.exp(-((x-1081.)/161.)**2-((y-341.)/61.)**2)
 value+=5.4*np.exp(-((x-264.)/123.)**2-((y-99.)/167.)**2)
 # Charcoal ash, behind the white foreground snow.
 flecks=rng.random(shape,dtype='float32')
 flecks=c.GaussianBlur((flecks<.00033).astype('float32'),(9,9),1.35)
 value-=flecks*(91.+34.*w)
 base=np.dstack((value+4.+.53*w,value,value-3.5+.47*z))
 move(st,'SkyGranite',u8(base),1,-130,-77,-.385)
 plume_x,plume_y=coords((375,1070))
 shift=field(plume_x.shape,103,38,rng)
 dx=field(plume_x.shape,23,11,rng)
 # Shape the oblique band as it steepens towards the right, with a narrow
 # tip just beyond the upright cross in the far field.
 breaks=[478,515,552,575,612,680,715,779,822,895,1000]
 top=np.interp(plume_x,breaks,[391,355,323,309,281,270,267,267,262,249,233])-130
 bottom=np.interp(plume_x,breaks,[390,398,391,388,382,372,366,355,353,348,333])-130
 notch=7.2*shift+3.6*dx+3.7*field(plume_x.shape,5,8,rng)
 p=ramp((plume_y-top+24.+notch)/42.)*ramp((bottom-plume_y+19.-notch)/35.)
 p*=ramp((plume_x-468.+12.*shift)/66.)
 # A second corner of the same mass dips into the upper edge of the field.
 crown=ramp((plume_x-851.+8.*dx+19.*shift)/70.)
 crown*=ramp((plume_y+.42*notch)/33.)*ramp((98.-plume_y+notch)/53.)
 p=np.maximum(p,crown)
 p*=np.clip(.97+.059*field(plume_x.shape,11,8,rng)+.036*field(plume_x.shape,5,3,rng),0.,1.12)
 color=np.full((*plume_x.shape,3),(39,33,30),np.float32)
 color+=(1.65*shift+dx*.63)[:,:,None]
 move(st,'CloudOverRidge',rgba(color,p*.659),2,1008,130,-.235)
 u,v=coords((353,802))
 streak=field(u.shape,67,20,rng)
 pressure=unit(.85+.23*streak)*ramp((789.-u)/317.)*ramp((116.-abs(v-227.-19.*np.sin(u*.008)+6.*streak))/79.)
 pressure*=.54+.59*np.exp(-((u-474.)/146.)**2)
 move(st,'CloudWest',rgba((35.,30.,27.),pressure*.59),2.2,-60,87,-.44)

def ground(st):
 rng=np.random.default_rng(3285)
 shape=326,2140
 x,y=coords(shape);x-=83;y+=555
 broad=field(shape,179,62,rng);rough=field(shape,41,6,rng)
 grain=field(shape,4,2,rng)
 crest=np.interp(x,[0,180,530,780,1050,1260,1580,1920],[634,646,636,645,638,615,601,584])
 crest+=3*broad+.92*rough
 value=72.+ramp((x-765)/900.)*11.+5.*broad+1.32*rough+.76*grain
 value-=13.*ramp((y-656)/145.)+4.*ramp((723-x)/438.)
 v=np.dstack((value+4.,value,value-3.7))
 a=ramp((y-crest+6)/11.)
 for i in range(148):
  px=int(rng.uniform(80,2100))
  py=int(np.interp(px-83,[0,600,1000,1920],[638,643,627,584])+rng.uniform(-2,92)-555)
  ww=int(rng.uniform(6,52))
  pts=np.array([(px,py),(px+ww//5,py-2),(px+ww//2,py+1),(px+ww,py+int(rng.uniform(-12,8)))],np.int32)
  col=(70.,65.,61.) if i%4 else (84.,79.,75.)
  c.polylines(v,[pts],False,col,int(rng.uniform(1,4)),c.LINE_AA)
 v=c.GaussianBlur(v,(15,15),2.35)
 move(st,'FarSnow',rgba(v,a),3.,-83,555,-.56)
def posts(st,left,frame):
 # Thin wire and glints separated from both the sky and the foreground.
 # Coordinates are 245 px below the reference canvas top.
 def assemble(im,ax,name,rods,lines,seam,exclude):
  field=im.astype('float32')
  lum=field[:,:,1]
  zone=np.zeros(lum.shape,np.float32)
  def draw(points,w):
   c.polylines(zone,[np.asarray(points,np.int32)],False,1.,w)
  for k,l in lines:draw(k,l)
  for k,l in rods:draw(k,l)
  zone=c.GaussianBlur(zone,(11,11),1.8)
  if exclude:zone*=1.-polygon(zone.shape,exclude)
  zone*=seam
  if name=='FenceEast':zone[173:311,758:951]=0.
  else:zone[295:,355:]=0.
  smooth=c.GaussianBlur(field,(27,27),6.9)
  delta=lum-smooth[:,:,1]
  a=unit((np.abs(delta)-1.02)/np.where(delta<0,np.maximum(21.,smooth[:,:,1]-8.),np.maximum(49.,171.-smooth[:,:,1])))
  a*=1.17*zone
  ink=np.where(delta[:,:,None]<0,np.array([17.,10.,7.]),np.array([179.,171.,162.]))
  patch=rgba(ink,a)
  xx=0 if name=='FenceWest' else 622
  end=712 if xx==0 else 1920
  move(st,name,patch[:,xx:end],5.,xx,245,ax)
 x,y=coords(left.shape)
 assemble(left,-.232,'FenceWest',[
 ([(123,74),(119,173),(115,240),(115,318)],31),
 ([(554,88),(555,171),(551,244),(551,316)],29)],[
 ([(0,126),(119,128),(282,136),(431,140),(560,140),(703,153)],12),
 ([(0,198),(119,200),(288,211),(423,213),(546,212),(706,216)],10),
 ([(0,265),(109,264),(304,272),(445,267),(582,276),(703,281)],9),
 ([(0,161),(120,125),(220,170),(289,209),(337,231),(488,323)],12),
 ([(312,224),(404,203),(504,156),(550,144)],17),
 ([(0,193),(20,227),(44,286)],12)],ramp((703.-x)/46.)*ramp((335.-y)/33.),None)
 x,y=coords(frame.shape)
 assemble(frame,-.39,'FenceEast',[
 ([(958,105),(965,163),(964,232),(958,287)],30),
 ([(1318,124),(1326,184),(1329,248),(1330,329),(1326,380)],25),
 ([(1647,133),(1658,190),(1663,259),(1657,343),(1657,407),(1682,420)],30)],[
 ([(605,146),(771,152),(829,150),(991,156),(1090,166),(1280,165),(1445,180),(1660,177)],11),
 ([(610,209),(770,217),(958,220),(1158,225),(1310,231),(1659,237)],10),
 ([(615,274),(876,280),(970,282),(1130,285),(1340,295),(1460,295)],8),
 ([(1063,194),(1135,260),(1224,315)],14),
 ([(1284,222),(1301,234),(1306,298)],15),
 ([(1374,347),(1661,373),(1744,400),(1841,337)],15)],ramp((x-637.)/35.),[(980,130),(990,103),(1076,119),(1096,359),(946,354),(959,301)])
 # Upper ends of two weathered markers stand behind the pile.
 for name,im,pts,ax,strength in [
  ('LeftMarker',left,[(534,300),(543,254),(521,244),(524,233),(548,242),(573,191),(589,198),(560,246),(599,261),(595,270),(558,259),(547,302)],-.232,.89),
  ('LostCross',frame,[(1398,393),(1419,309),(1390,306),(1392,297),(1422,297),(1434,249),(1447,253),(1437,298),(1481,301),(1480,308),(1434,308),(1417,409)],-.42,.93)]:
  x0,y0,w,h=c.boundingRect(np.int32(pts))
  pad=6
  x0-=pad;y0-=pad
  m=matte(im,pts,1.95)
  move(st,name,rgba(im,m*strength)[y0:y0+h+pad*2,x0:x0+w+pad*2],5.6,x0,245+y0,ax)
 # Fine sagging thread descending across the left grave.
 line=np.zeros((132,400,4),np.uint8)
 c.line(line,(0,5),(394,117),(32,26,22,148),4,c.LINE_AA)
 c.line(line,(1,3),(395,115),(130,129,124,137),1,c.LINE_AA)
 line[:,:,3]=u8(line[:,:,3]*ramp(np.arange(400)/117.)*ramp((400-np.arange(400))/50.)*.58)
 move(st,'SlantWire',line,5.8,405,526,-.31)

def build():
 st=Stack(D,FIRST,LAST)
 cloud(st);ground(st)
 pics=dict(source([1124,1192]))
 left=remap(pics[1192],1192,-.232,0,245,786,446)
 posts(st,left,pics[1124][245:691],)
 st.dump('background.json')
 test=Scene([D/'background.json'])
 save(R/'background.jpg',u8(test.render(1124).astype('float32')*2.4))
if __name__=='__main__':build()
