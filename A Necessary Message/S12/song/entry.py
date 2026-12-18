"""The first press of the black calligraphic plate, F4327.
The exposed marks precede this scene by one frame. They are delivered
to the adjacent shot in lead.json and excluded from layers.json.
"""
from art import *
FIRE=D.parent/'fire'
def take(n):return frame(n)
@lru_cache(1)
def precam():
 rows=np.loadtxt(str(FIRE/'camera'/'lenses.csv'),delimiter=',')
 return {int(n):sr(s,x,y) for n,s,x,y,*_ in rows}
def pre(n=4327):
 poses=precam()
 m=chain(poses[n],inv(poses[n-1]))
 first,second=[v for _,v in grab([n-1,n])]
 return warp(first,m,SIZE,False,cv.INTER_CUBIC,cv.BORDER_REPLICATE),second
def inspect():
 base,v=pre()
 d=gray(base).astype(U)-gray(v).astype(U)
 color=np.minimum(255.,np.maximum(0.,d*3.+10.))
 bias=np.abs(U(v)-U([30.,27.,25.])).mean(axis=2)
 margin=fade(bias,31.,3.)
 rows=[margin*255.,color]
 for name,i in zip(('threshold','delta'),rows):
  grid(cv.cvtColor(u8(i[:660,575:1580]),cv.COLOR_GRAY2BGR),name,(575,0,1580,660),50,1205)
 q=v[:621,600:1620]
 dark=np.percentile(q.reshape(-1,3),[.2,1,3,6,10],axis=0)
 print('dark',dark.astype(int).tolist())
 for rect in [(830,62,891,145),(999,108,1071,130),(1127,70,1333,100),(1132,290,1161,380),(848,399,905,448)]:
  q=v[box(rect)].reshape(-1,3)
  pixels=q[np.argsort(q.mean(1))[:int(.12*len(q))]]
  print(rect,'dark pixels',np.median(pixels,axis=0))
 grid(v[:660,575:1580],'entry_grid',(575,0,1580,660),50,1320)
 dump('before',np.vstack([base[:644,600:1530],v[:644,600:1530]]))
 dump('phraseclose',up(v[294:595,1257:1453],(588,903)))


def density(ref,source,color):
 q=U(ref);d=U(color)-q
 scale=np.sum(d*d,axis=2)
 alpha=clip(np.sum((U(source)-q)*d,axis=2)/np.maximum(scale,6.))
 contrast=np.sqrt(scale/3.)
 return alpha,contrast
def inkpen(ref,source,color,cut,core=0.):
 a,contrast=density(ref,source,color)
 diff=np.mean(abs(U(source)-U(color)),axis=2)
 strength=fade(contrast,7.,23.)
 pattern=clip(a*1.016)*strength+U(core)*(1.-strength)
 near=fade(diff,21.,6.)
 return clip(pattern*(.64+.36*np.maximum(near,a)))*cut
def glyphs(plan,ref,img):
 # Text lies on a clockwise-rotated lower-case column.
 l=1115;r=1360;bottom=432
 base=cv.rotate(ref[:bottom,l:r],cv.ROTATE_90_COUNTERCLOCKWISE)
 value=cv.rotate(img[:bottom,l:r],cv.ROTATE_90_COUNTERCLOCKWISE)
 x,y=rectmap((0,0,bottom,r-l))
 # Procedural grade from the low, blue-black head to the brown foot.
 positions=(0.,87.,159.,208.,266.,338.,430.)
 tones=U([[25.,21.,20.],[40.,32.,27.],[53.,43.,37.],[58.,46.,39.],[48.,40.,33.],[36.,30.,26.],[31.,27.,22.]])
 color=np.stack([np.interp(x,positions,h) for h in tones.T],axis=-1).astype(U)
 color-=((y-90.)*.016)[:,:,None]
 outlines=[
 ('T',[
  'M-18 14 L49 14 49 99 46 99 Q45 17 23 17 L14 17 Q9 18 9 34 L9 196 Q9 219 25 220 L25 224 -14 224Z']),
 ('H',[
  'M59 14 L108 14 108 17 Q92 17 92 34 L92 63 Q92 74 102 74 L141 74 Q150 74 150 64 L150 34 Q150 17 132 17 L132 14 184 14 184 17 Q167 17 167 35 L167 204 Q167 220 182 220 L182 223 134 223 134 221 Q151 220 151 202 L151 89 Q151 77 142 77 L101 77 Q92 77 92 89 L92 200 Q92 220 109 220 L109 224 58 224 58 221 Q75 221 75 200 L75 35 Q75 17 59 17Z']),
 ('E',[
  'M390 167 Q364 225 300 226 C167 226 149 15 302 14 Q343 15 378 42 L397 40 236 190 229 183 343 80 C371 46 347 16 302 16 C170 17 174 221 304 221 Q358 221 381 165Z',
  'M230 180 Q295 126 343 80 L349 78 238 190Z'])]
 for j,(name,paths) in enumerate(outlines):
  hard=shape(*paths,size=(bottom,r-l),feather=.42)
  if name=='E':
   wide=shape('M387 173 C360 220 306 241 247 208 C175 171 179 72 239 34 Q295 -4 365 38 L388 44 218 197',stroke=42,size=(bottom,r-l),feather=2.1)
   wide=np.maximum(wide,cv.dilate(hard,None,iterations=11))
   wide*=fade(x,182.,198.)
  else:wide=cv.dilate(hard,None,iterations=9)
  coverage=inkpen(base,value,color,wide,hard)
  # The dark splash is a separate pass. Retain ink at the crossing but
  # avoid placing the brush's horizontal tail in the stem of the H.
  if name!='E':coverage*=fade(x,110.,118.)*fade(x,141.,130.)*(-1.)+1.
  coverage*=fade(coverage,.07,.26)
  tex=cv.rotate(paint(color,coverage),cv.ROTATE_90_CLOCKWISE)
  tag='AtDusk.Cap.'+name
  plan.expose(tag,save(tag,tex),152.+j*.015,4327,4327,l,0,role='title',letter=name)
def sign(plan,ref,img):
 rect=(646,0,1275,673)
 l,t,r,b=rect;x,y=rectmap(rect);size=(r-l,b-t)
 base=ref[box(rect)]
 v=img[box(rect)]
 # Hairline and drybrush fibres at the edge of the left-facing spear.
 def band(paths,stroke):
  return shape(*paths,where=(l,t),size=size,feather=1.3,stroke=stroke)
 orbit=['M798 174 C821 120 905 24 937 -15 Q904 13 900 66 Q855 159 798 174',
 'M991 -10 Q1018 37 1054 57 L1100 127 1082 160',
 'M829 66 L932 99 Q998 108 1068 115 L1124 129 1213 121',
 'M931 220 L940 95','M943 70 L951 -6','M979 59 L977 -7',
 'M824 -3 L872 37','M735 0 Q707 29 745 62','M779 74 L802 79']
 rays=['M1084 145 L1014 263 939 347 871 431 770 523 702 622',
 'M875 311 L873 573','M773 580 L722 615','M1090 146 L1176 239 1301 365']
 major=band(orbit,33)
 rich=band(['M978 -34 Q1048 42 1097 136'],68)
 major=np.maximum(major,rich)
 halo=band(rays,20)
 halo=np.maximum(halo,band(['M866 397 L879 456'],72))
 primary=band(['M855 84 L937 100 1061 115 1166 125','M1027 47 L1086 126','M812 168 L868 79 918 7'],4)
 core=band(['M871 414 L875 450'],19)
 black=U([30.,25.,21.])+fade(y,202.,494.)[:,:,None]*U([0.,1.,2.])
 for j,(name,guide,support) in enumerate([('Comet',major,primary),('Spur',halo,core)]):
  pressure=inkpen(base,v,black,guide,support)
  dark=fade(U(gray(v)),74.,32.)
  strength=fade(U(gray(base))-U(gray(v)),2.,12.)
  pressure*=np.maximum(strength,(dark+.03)*support)
  pressure*=fade(pressure,.04,.21)
  if j==0:pressure*=1.-fade(x,1138.,1170.)*fade(np.abs(y-124.),16.,22.)
  if j==1:
   pressure*=1.-fade(x,945.,969.)*fade(y,313.,359.)
   pressure*=1.-fade(x,1140.,1171.)*fade(y,194.,261.)
  tag='AtDusk.Ink.'+name
  plan.expose(tag,save(tag,paint(black,pressure)),152.4+.05*j,4327,4327,l,t,role='dark_ink')
def captions(plan,ref,img):
 words=[('Rage',1280,314,1306,424),('Peace',1280,443,1306,590),
 ('Index',1332,313,1446,345),('Seal',1331,396,1369,434),('FarSeal',1522,393,1553,443)]
 for j,(name,l,t,r,b) in enumerate(words):
  page=ref[t:b,l:r]
  v=img[t:b,l:r]
  color=U([247.,249.,252.])
  a,d=density(page,v,color)
  mask=clip(a)*fade(a,.09,.28)*fade(U(gray(v)),77.,157.)
  if name=='Index':
   x,y=rectmap((l,t,r,b))
   mask*=fade(y,315.,321.)*fade(y,339.,333.)
  if np.max(mask)<.12:continue
  key0='AtDusk.Silver.'+name
  plan.expose(key0,save(key0,paint(color,mask)),153.+.02*j,4327,4327,l,t,role='fine_print')
def inspect_press(plan,ref,v):
 sys.path.insert(0,str(PROJECT))
 from Studio.layers import Scene
 sc=Scene([dict(layers=plan.layers)],0,1080,0)
 black=sc.render(4327)
 sc.bg=255
 white=sc.render(4327)
 q=u8(U(black)+(U(white)-black)*U(ref)/255.)
 dump('entry_marks',np.hstack([black[:680,623:1560],white[:680,623:1560]]))
 dump('entry_pair',np.hstack([v,q]))
 dump('entry_proof',np.vstack([v[:662,644:1560],q[:662,644:1560]]))
 err=cv.absdiff(v,q);diff=cv.absdiff(v,ref)
 for r in [(789,0,1118,221),(1125,0,1355,390),(1275,316,1453,593),(786,204,995,507)]:
  print(r,'MAE before, after',round(float(diff[box(r)].mean()),3),round(float(err[box(r)].mean()),3))
def build():
 p=Plan();under,v=pre()
 glyphs(p,under,v);sign(p,under,v);captions(p,under,v)
 p.finish('lead')
 inspect_press(p,under,v)
if __name__=='__main__':
 if len(sys.argv)>1:inspect()
 else:build()
