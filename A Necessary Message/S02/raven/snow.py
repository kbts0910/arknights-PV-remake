"""Three snow masses on separate cels, a dry wash and a traveller."""
from cut import *
# Bounds of the coat, shoulder, legs and the few strokes separating off behind the sleeve.
COAT={
606:'139,205 154,179 209,171 220,127 267,131 280,148 316,137 328,190 306,213 262,207 259,222 239,227 234,249 209,249 212,215 172,226',
609:'157,171 185,142 202,102 250,100 272,116 260,136 305,193 281,207 257,165 247,184 253,217 238,232 222,211 219,251 174,248 179,202 162,197',
612:'128,143 175,116 193,110 178,86 200,63 235,63 238,101 256,120 293,160 284,191 264,182 250,158 244,164 257,199 236,230 213,216 205,214 205,243 173,242 175,208 145,217 125,197 144,176',
615:'102,198 136,157 148,112 175,62 213,55 214,81 248,77 273,148 282,177 257,190 246,157 225,167 239,210 227,230 201,212 185,203 182,246 156,248 160,201 121,220',
618:'94,183 118,104 139,101 139,61 151,45 198,54 202,85 231,84 265,151 277,173 262,194 249,188 230,147 212,153 219,231 197,224 184,194 173,199 168,247 142,243 148,198 123,207 89,200',
622:'56,204 100,141 105,110 127,97 130,73 117,46 181,44 180,67 211,105 231,132 268,156 267,194 243,191 220,147 197,160 205,184 202,223 182,231 176,197 157,221 145,252 125,254 128,219 111,203 96,221 87,203',
624:'35,202 64,155 96,110 115,89 124,64 104,23 159,27 170,81 211,120 250,161 255,196 232,201 217,174 195,164 185,199 197,242 174,254 159,226 139,237 132,279 106,279 109,222 86,226 74,232 68,207',
627:'35,214 61,153 93,124 109,82 151,70 168,110 204,143 242,164 251,202 242,225 218,221 203,186 172,186 180,240 185,282 85,282 84,240 65,256 23,252',
631:'21,256 47,179 85,147 98,124 125,114 168,139 173,169 206,185 232,223 237,265 208,268 187,247 161,248 155,286 4,286',
634:'48,284 69,238 91,207 91,188 144,209 174,250 178,290'}
TIMES=list(COAT)
def caller(p,n,ref,title,z,x,y):
 e=TIMES[TIMES.index(n)+1]-1 if n!=634 else 637
 if n==618:keys=[at(n,x,y),at(620,x,y),at(621,x,y,a=.66)]
 elif n==622:keys=[at(621,x,y,a=.46),at(n,x,y),at(e,x,y)]
 else:keys=[at(q,x,y) for q in spans(n,e)]
 p.place(title+'_%03d'%n,ref,z,keys)
def traveller(p,n,im):
 u=clearbars(im[TOP+290:TOP+581,767:1107],n,290)
 g=window(u.shape[:2],COAT[n],3.1)
 sky=np.interp(n,[606,609,612,615,618,622,624,627,631,634],[223,224,226,228,233,236,238,242,244,244])
 bg=np.zeros_like(u,dtype=U);bg[:]=[sky+1,sky,sky-2]
 if n>=615:
  hem=np.array([193,199,203,219,258,301,345])[TIMES.index(n)-3]
  a,b=np.meshgrid(np.arange(340),np.arange(291))
  shadow=(hem+.09*(a-76))
  wash=maskfade(b-shadow,-8,4)*maskfade(b-shadow,54,23)
  bg-=wash[:,:,None]*[12.,20.,26.]
 opacity=unmix(u,bg,g,lo=8.,hi=73.)
 a=opacity[:,:,3]
 # Thin pale areas on the cloak belong to the traveller, so stop sword dots leaking through.
 if n>=618:
  core=cv.morphologyEx((a>147).astype('uint8'),cv.MORPH_CLOSE,np.ones((8,6),'uint8'))
  tint=(clip(1-a.astype(U)/255)*.81*blur(core.astype(U),1.2)*g)
  c=a.astype(U)/255.
  new=opacity[:,:,:3]*c[:,:,None]+np.minimum(246,u)*tint[:,:,None]
  opacity=rgba(new/np.maximum(.02,c+tint)[:,:,None],clip(c+tint))
 ref=write('wanderer_%03d'%n,opacity)
 caller(p,n,ref,'R13_Wanderer',13,767,290)

# Descent in the frame, not a lateral drag. The two hills and foreground are redrawn
# against independent crest and bank guides at each exposure.
LEVEL={
606:( 88,.045,.0,.0),609:(72,.105,.0,.0),612:(48,.40,.066,.12),615:(20,.57,.32,.38),
618:(  0,.78,.69,.84),622:(-5,.97,.84,1.),624:(15,1.,.80,.99),
627:( 52,.89,.77,.86),631:(107,.87,.64,.7),634:(203,.82,.54,.7)}
BANDS=[
 ('Spine',3,0,1360,[(0,351),(66,385),(147,399),(258,418),(361,442),(427,449),(499,432),(568,446),(653,421),(684,424),(759,458),(810,474),(948,480),(1040,494),(1132,490),(1200,523),(1360,525)],[(0,643),(193,602),(340,510),(477,494),(628,508),(751,519),(888,518),(991,548),(1234,564),(1360,547)]),
 ('East',4,1140,1808,[(1140,552),(1220,533),(1290,517),(1364,493),(1396,463),(1430,453),(1461,443),(1513,448),(1540,442),(1607,481),(1630,505),(1704,544),(1808,595)],[(1140,577),(1207,562),(1280,531),(1365,563),(1541,544),(1620,572),(1808,622)]),
 ('Snowbank',5,0,775,[(0,371),(138,409),(258,429),(332,445),(415,464),(467,470),(508,495),(554,524),(601,543),(688,570),(775,630)],[(0,681),(775,685)])]
def patches(rng,shape,amount):
 # Flecks accumulated by a dry flat brush.
 w,h=shape
 out=np.zeros((h,w),U)
 for k in range(round(w*amount)):
  x,y=rng.uniform(0,w),rng.uniform(0,h)
  v=rng.normal(-.48,.72)
  l=max(7,rng.normal(14,7))
  wd=max(1,rng.normal(2.6,2.2))
  val=float(rng.normal(-.023,.22))
  for z in range(int(rng.uniform(1,5))):
   start=np.float32([x+rng.normal(0,1.7),y+rng.normal(0,1.8)])
   points=np.array([start,start+np.float32([l*np.cos(v+.18)*.47,l*np.sin(v+.18)*.52]),start+np.float32([l*np.cos(v),l*np.sin(v)])])
   cv.polylines(out,[np.int32(points)],False,val+float(rng.normal(0,.05)),max(1,int(wd*float(rng.uniform(.3,1.)))),cv.LINE_AA)
 return out
def landscape(p,n):
 rng=np.random.default_rng(903+n)
 rise,*pressure=LEVEL[n]
 for k,(name,z,l,r,roof,base) in enumerate(BANDS):
  if pressure[k]<.001 or n==634:continue
  shape=(r-l,300)
  top=322
  x,y=np.meshgrid(np.arange(l,r,dtype=U),np.arange(top,top+300,dtype=U))
  coords=np.arange(l,r,dtype=U)
  rough=np.array([field(rng,29,(r-l,2))[0],field(rng,4,(r-l,2))[0]])
  graphite=field(rng,8,shape)*1.7+field(rng,2,shape)*1.7+field(rng,3,shape)*1.1
  roam=[-2,0,-4,6,0,6,8,-11,-18,1][TIMES.index(n)]
  if k==1:roam*=-1.
  crest=np.interp(coords-roam,*zip(*roof))+rise+rough[0]*4+rough[1]*2.6
  root=np.interp(coords-roam,*zip(*base))+rise+field(rng,18,(r-l,2))[0]*6
  turn=y-crest[None,:]-graphite
  low=y-root[None,:]+graphite
  if k==1:low-=19.
  if k==0:low+=8.
  line=maskfade(turn,-7,13)*maskfade(low,4,-13)
  ground=maskfade(turn,-23,52)*maskfade(low,19,-22)
  a=.28*ground+.72*line
  if k==0:
   a*=np.interp(x,[0,65,241,305,452,658,824,970,1065,1173,1360],[.84,.79,.68,.51,.61,.47,.32,.35,.27,.48,0])
  if k==1:
   a*=np.interp(x,[1140,1261,1344,1510,1551,1629,1721,1808],[.04,.15,.58,.83,.89,.63,.45,0])
  if k==2:
   a*=np.interp(x,[0,140,380,487,613,730,775],[.94,.76,.56,.47,.2,.06,0])
  air=patches(rng,shape,.64 if k!=2 else .87)
  mottled=field(rng,21,shape)+field(rng,5,shape)*.59+field(rng,2,shape)*.46+field(rng,1,shape)*.37
  tide=clip(.93+.116*mottled+.3*air)
  a*=tide*[.78,.91,.80][k]
  if n<=615:a*=.45+.55*maskfade(x,588,287) if k!=1 else 1.
  # Pale dry strokes extend from a cloudy boundary a few pixels beyond the ridge.
  a+=np.abs(air)*maskfade(turn,-79,-20)*maskfade(low,84,14)*(.46+.24*field(rng,3,shape))
  a=blur(clip(a),.49)
  if k>0:a*=maskfade(x,float(l),float(l+90)) if l else 1.
  a*=maskfade(x,float(r),float(r-69)) * pressure[k]
  if np.max(a)<.02:continue
  col=[(161,149,133),(158,147,136),(141,130,118)][k]
  drift=field(rng,13,shape)*3.4+field(rng,2,shape)*5.9+field(rng,1,shape)*5.9+air*39
  ref=write('mountain_%s_%03d'%(name,n),ink(a,col,drift))
  caller(p,n,ref,'R%02d_'%z+name,z,l,top)
def broken(p):
 rng=np.random.default_rng(136)
 for i,n in enumerate([606,609,612,615,618,622,624,627,631,634,638,641,643,647,649,652,656,659,663,666,668,672,674,677,681,685]):
  if n<618:
   continue
  # Evenly coloured fibres break up into drifting dry strokes as the black ground falls away.
  # Expose separate corners to avoid laying a slab of opacity over the scene.
  nextbeat={618:622,622:624,624:627,627:631,631:634,634:638,638:641,641:643,643:647,647:649,649:652,652:656,656:659,659:663,663:666,666:668,668:672,672:674,674:677,677:681,681:685,685:689}[n]
  for j in range(2):
   w,h=340,596
   a=patches(rng,(w,h),.72+1.8*rng.random())
   x=np.arange(w)
   if j==0:x=w-1-x
   wt=maskfade(x,9,342)[None,:]
   grain=field(rng,2,(w,h))*.65+field(rng,15,(w,h))*.33+field(rng,1,(w,h))*.73
   f=clip((.32+.38*grain)*np.abs(a))*wt
   f[:16]*=np.linspace(0,1,16)[:,None];f[-25:]*=np.linspace(1,0,25)[:,None]
   ref=write('dry_%d_%03d'%(j,n),ink(f,[136,124,112]))
   opacity=float(np.interp(n,[618,625,637,648,656,661,668,678,685],[.08,.8,.42,.67,1.,1.14,1.25,.89,.52]))
   if j==0:opacity*=.64
   p.cel('R02_Edge_%d_%03d'%(j,n),ref,2+j*.01,n,nextbeat-1,min(1.,opacity),x=1580*j,y=-19)
if __name__=='__main__':
 p=Plan()
 for n,y in wide(TIMES):
  traveller(p,n,y);landscape(p,n)
 broken(p);p.finish('snow')
