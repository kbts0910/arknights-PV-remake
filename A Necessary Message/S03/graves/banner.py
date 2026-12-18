"""Central pennant. Pole, wind exposures and free charcoal swipes are independent."""
from stage import *
def shaft(st,ref):
 # The pole runs behind the rigging near the bottom, in front of the cloth.
 x0,y0=919,13
 tex=ref[13:730,919:1090].copy()
 x,y=coords(tex.shape);x+=x0;y+=y0
 xpos=np.interp(y,[20,36,62,96,155,225,318,419,508,581,641,732],[1065,1062,1058,1051,1041,1028,1013,995,980,967,957,940])
 width=np.interp(y,[27,54,64,71,81,91,121,217,381,552,699],[.6,5.4,4,9.2,6,6.3,5.2,5.3,4.7,4.6,4.5])
 alpha=ramp((width+1.15-np.abs(x-xpos))/1.87)*ramp((y-25)/4.)*ramp((708-y)/22.)
 move(st,'BannerSpear',rgba(tex,alpha),8.7,x0,y0,-.833)
 # Small dry stems and ties are not part of the cloth.
 grass=ref[550:722,867:1047].copy()
 m=np.zeros(grass.shape[:2],np.float32)
 for pts,width in [
  ([(15,4),(20,70),(32,100),(43,124),(53,144)],11),
  ([(15,62),(37,110),(55,122),(90,140)],6),
  ([(10,83),(36,103),(97,125),(117,140)],7),
  ([(66,138),(74,96),(111,130),(103,156)],4),
  ([(82,108),(105,120),(127,101),(147,109),(151,52)],5),
  ([(108,147),(121,109),(155,72),(158,46)],7),
  ([(82,120),(103,156),(128,121),(139,105),(144,53)],5)]:
  c.polylines(m,[np.int32(pts)],False,1.,width)
 difference=c.absdiff(grass,c.GaussianBlur(grass,(13,13),3.6)).astype('float32').mean(axis=2)
 a=c.GaussianBlur(m,(5,5),1.)*unit((difference-2.)/6.3)
 move(st,'BrittleGrass',rgba(grass,a*.47),9.64,867,550,-1.024)
 # Anchor the brittle ends in the clump instead of letting the highlighted
 # fragments sit above it. These fine stems are visible in the loose snow.
 twigs=np.zeros((189*3,199*3,4),np.uint8)
 def pen(points,color,width):
  c.polylines(twigs,[np.int32((np.asarray(points)-[849,534])*3.)],False,color,max(1,round(width*3)),c.LINE_AA)
 rng=np.random.default_rng(7561)
 for i in range(81):
  x=int(rng.uniform(911,982))
  y=int(rng.uniform(686,718))
  bend=int(rng.uniform(-27,26))
  length=int(rng.uniform(21,94))
  pen([(x,y),(x+bend*.37,y-length*.48),(x+bend,y-length)],(int(rng.integers(21,57)),int(rng.integers(21,56)),int(rng.integers(16,54)),int(rng.integers(93,169))),rng.uniform(.45,1.45))
 for pts,width in [
   ([(934,701),(932,675),(916,653),(889,619),(886,542)],1.26),
   ([(944,692),(928,662),(924,650),(921,678)],1.1),
   ([(962,701),(976,661),(997,630),(1008,612)],1.32),
   ([(980,695),(998,670),(1013,637),(1021,595)],1.45),
   ([(985,703),(996,660),(998,632)],1.73),
   ([(949,697),(957,648),(977,655),(985,644)],1.2)]:
  pen(pts,(27,22,16,208),width+1.8)
  pen(pts,(144,147,161,203),width)
  pen(pts[-2:],(199,204,220,214),width*.62)
 twigs=c.resize(twigs,(199,189),interpolation=c.INTER_AREA)
 twigs[:,:,3]=u8(twigs[:,:,3].astype('float32')*.196)
 move(st,'RimeStems',twigs,9.65,849,534,-1.027)
 # The bent grass gathers into a dense clump at ground level.
 turf=ref[538:710,868:1043].copy()
 xx,yy=coords(turf.shape);xx+=868.;yy+=538.
 h=np.interp(xx,[868,881,894,922,942,966,990,1012,1030],[686,675,656,628,651,643,614,630,655])
 noise=field(xx.shape,5,8,rng)
 weight=ramp((yy-h+9.+noise*14.)/24.)*ramp((710.-yy)/16.)*ramp((xx-878.)/40.)*ramp((1027.-xx)/24.)
 # Restore the fine fibres only in the central tuft and trim the shaft edge.
 weight*=ramp((xx-1015.+np.clip(671.-yy,0,64)*.19)*(-1./7.))
 weight*=ramp((np.abs(xx-(1066.-.17*yy))-2.5)/4.1)
 move(st,'FrozenTuft',rgba(turf,weight*.94),9.61,868,538,-1.027)


def pennant(im,n):
 x0,y0=969,82
 x,y=coords(im.shape);x+=x0;y+=y0
 # Interpolate the fold width and ragged return from eight tracked landmarks.
 s=np.interp(n,[1124,1137,1143,1159,1173,1185],[0,.03,.22,.79,1.,.95])
 ll=np.interp(y,[86,115,153,195,245,312,365,371,384,395,408,425,478,530,570,625,656],
    [1050,1044,1036,1025,1012,995,982,989,1003,1020,1020,1019,1016,1011,1005,1006,1004])
 ll+=s*np.interp(y,[108,215,278,336,380,418,480,556,610],[1,4,5,7,7,14,15,18,21])
 rr=np.interp(y,[96,143,180,215,248,267,280,318,337,381,415,463,487,520,542,585,605,630],
    [1055,1060,1063,1066,1068,1062,1067,1074,1068,1070,1075,1081,1084,1080,1071,1069,1069,1053])
 rr+=s*np.interp(y,[96,186,263,310,379,460,510,561,595],[1,1,5,3,8,5,6,21,24])
 toe=np.interp(x-21*s,[980,1006,1011,1015,1023,1036,1043,1046,1062,1069,1086],
   [632,650,642,629,621,613,601,579,583,589,591])
 rng=np.random.default_rng(983*n)
 grain=field(im.shape,2,4,rng)*1.1+field(im.shape,5,13,rng)*.69
 board=ramp((y-90.)/14.)*ramp((x-ll+1.9+grain)/4.)*ramp((rr-x+2.+grain)/4.)
 board*=ramp((toe-y+2.4+grain*1.3)/5.)
 # A thin slit in the fly resolves as the cloth tightens.
 dark=im[:,:,1].astype('float32')
 hole=ramp((y-348.)/33.)*ramp((504.-y)/31.)*ramp((dark-41.)/10.)*ramp((x-1048)/6.)
 board*=1.-hole
 # A separate pole will cover the centre of the triangle. Suppress its
 # bright glint where the texture and the moving staff overlap.
 xline=1066.6-.17*y
 mask=(np.abs(x-xline)<6)&(y<390)&(dark>43.)
 clean=c.morphologyEx(im,c.MORPH_OPEN,np.ones((3,9),'uint8'))
 tex=np.where(mask[:,:,None],clean,im)
 # Keep this layer free of crossing snowflakes.
 k=(dark>72.)&(y>310)
 tex[k]=c.medianBlur(tex,7)[k]
 return rgba(tex,board)
def wisps(st,n,im):
 # Sharp black brush, red stain, retreating echo. Each gesture is stamped
 # independently of the banner and the foreground wire.
 marks=[
 (1163,1165,(966,212,1107,322)),(1173,1175,(1064,160,1157,249)),
 (1177,1179,(1483,355,1611,466)),(1183,1186,(961,175,1043,281)),
 (1190,1192,(1066,83,1172,254)),(1192,1194,(1069,271,1142,352)),
 (1198,1199,(1063,47,1106,94)),(1201,1204,(1062,44,1162,159)),
 (1207,1210,(1069,36,1155,172)),(1209,1212,(1092,174,1158,280))]
 for i,(a,b,box) in enumerate(marks):
  if n!=a:continue
  x0,y0,x1,y1=box
  brush=im[y0:y1,x0:x1].astype('float32')
  x,y=coords(brush.shape);x+=x0;y+=y0
  # Local cool loss relative to the unobscured sky, with a separate red
  # tint. This does not include any sky texture or white snow colour.
  v=brush[:,:,1]
  lit=np.interp(y,[0,120,270,335,450],[49,54,56,58,63])
  loss=unit((lit-v-4.)/(lit-9.))*ramp((lit-v-7.)/14.)
  taper=ramp((x-x0)/9.)*ramp((x1-x)/9.)*ramp((y-y0)/9.)*ramp((y1-y)/9.)
  left=(y+.976*tick(n))/scale(n)
  edge=1066.-.17*left
  if i in (0,3):
   taper*=np.maximum(ramp((edge-x-3.5-.023*(left-100))/5.),ramp((x-1066.)/6.))
  elif i==2:
   taper*=ramp((y-366.)/26.)
  else:
   taper*=ramp((x-1062.-(left-180.)*.070)/10.)
  ink=(brush-v[:,:,None])*.92+9.
  img=rgba(ink,taper*loss)
  if img[:,:,3].max()<40:continue
  st.track(f'Charcoal{a}',img,8.64,[[k,x0,y0-(k-a),1.,float(np.interp(k,[a,b-1,b],[1.,.93 if i in (0,4,8) else .58,.46 if i==0 else .22])),0.] for k in range(a,b+1)])
def build():
 st=Stack(D,FIRST,LAST)
 cues=[1124,1129,1134,1139,1143,1147,1159,1166,1171,1178,1183,1186,1193,1199,1204,1210,1215]
 starts=[1136,1163,1173,1177,1183,1190,1192,1198,1201,1207,1209]
 wind={}
 for n,im in source(set(cues+starts)):
  if n==1124:shaft(st,im)
  if n in starts:wisps(st,n,im)
  if n not in cues:continue
  cloth=remap(im,n,-.84,969,82,151,581)
  if n>1186:
   k={1193:1186,1199:1178,1204:1171,1210:1178,1215:1186}[n]
   a=ramp((np.arange(581)-283.)/34.)
   cloth=u8(cloth*(1.-a[:,None,None])+wind[k]*a[:,None,None])
  wind[n]=cloth
 for i,n in enumerate(cues):
  start=FIRST if i==0 else n
  stop=cues[i+1]-1 if i+1<len(cues) else LAST
  img=pennant(wind[n],n)
  move(st,'Pennant'+str(n),img,8.61,969,82,-.84,start,stop)
 st.dump('banner.json')
 sc=Scene([D/p for p in ['background.json','markers.json','banner.json']])
 rows=[]
 for n,f in source([1124,1147,1163,1178,1191,1207]):
  pair=np.hstack([f[:668,925:1160],sc.render(n)[:668,925:1160]])
  rows.append(u8(pair.astype('float32')*2.4))
 save(R/'banner_compare.jpg',np.vstack([np.hstack(rows[:3]),np.hstack(rows[3:])]))
if __name__=='__main__':build()
