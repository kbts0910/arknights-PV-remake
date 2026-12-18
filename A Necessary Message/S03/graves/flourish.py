"""Secondary charcoal strikes and the granular bloom around moving white type."""
from stage import *
def wet_edges(st):
 rng=np.random.default_rng(44390)
 style={
 'VerseLike':(5.1,.35),'VerseDust':(4.7,.34),'VerseFalling':(2.1,.128),
 'VerseHope':(2.3,.13),'VerseIs':(1.9,.11),'GroundSpark':(3.8,.178),
 'GroundOnThe':(4.5,.10),'GroundWhite':(4.5,.115),'GroundEcho':(3.9,.19)}
 for manifest in ['verse.json','ground.json']:
  for ob in json.loads((D/manifest).read_text('utf8'))['layers']:
   name=ob['name']
   if name not in style:continue
   sigma,pressure=style[name]
   ink=read(ROOT/ob['file'])[:,:,3].astype('float32')/255.
   pad=int(3.*sigma+2)
   a=c.copyMakeBorder(ink,pad,pad,pad,pad,c.BORDER_CONSTANT)
   spread=c.GaussianBlur(a,(0,0),sigma)
   # Make the halo from irregular flecks, leaving the strokes untouched.
   speck=rng.random(a.shape,dtype=np.float32)
   halo=spread*pressure*(1.-a)*(.15+.94*(speck>.857)*5.91)
   halo=np.minimum(.47,halo)
   halo[halo<.009]=0.
   keys=[]
   for n,x,y,s,o,r in ob['keys']:
    f=1.
    if name.startswith('Ground'):
     f=np.interp(n,[1189,1193,1194,1214,1221],[1.6,1.51,.82,.64,.0])
    if name=='VerseDust':f=np.interp(n,[1162,1176,1188,1193,1221],[1.03,.94,.79,.88,.17])
    if name=='VerseLike':f=np.interp(n,[1156,1168,1182,1194],[1.27,1.02,.51,.19])
    keys.append([n,x-pad,y+124.-pad,s,min(1.,o*f),r])
   st.track(name+'Halo',rgba((241.,234.,229.),halo),ob['z']-.012,keys)
def stains(st):
 # Each hand-gated local pressure window is active only on the original
 # drawing and its brief fading exposure. The texture contains no opaque sky.
 features=[
 (1136,1136,[(1306,569),(1348,571),(1352,626),(1306,630)],.8),
 (1136,1136,[(1623,634),(1657,638),(1659,676),(1622,678)],.76),
 (1162,1162,[(1162,528),(1216,528),(1218,595),(1160,595)],.82),
 (1163,1165,[(988,252),(1010,239),(1087,229),(1102,238),(1097,257),(1080,293),(993,284)],.80),
 (1171,1173,[(1273,551),(1316,534),(1333,554),(1317,592),(1270,582)],.74),
 (1178,1180,[(1649,506),(1702,478),(1718,489),(1721,564),(1706,578),(1642,535)],1.),
 (1182,1184,[(1312,415),(1355,383),(1373,425),(1363,443),(1333,444)],.72),
 (1183,1185,[(1452,395),(1481,365),(1502,378),(1495,447),(1458,428)],.84),
 (1184,1186,[(1443,528),(1482,485),(1497,486),(1515,538),(1506,570),(1451,556)],.94),
 (1192,1194,[(1058,281),(1080,287),(1125,324),(1122,339),(1105,348),(1062,332)],.87),
 (1209,1210,[(993,195),(1042,201),(1080,214),(1088,237),(1007,228)],.89)]
 t0=set(a for a,b,p,s in features)
 for n,im in source(t0):
  for i,(a,b,points,factor) in enumerate(features):
   if a!=n:continue
   x,y,w,h=c.boundingRect(np.asarray(points,np.int32))
   crop=im[y:y+h,x:x+w].astype('float32')
   L=crop[:,:,1]
   limit=matte(crop,np.array(points)-[x,y],2.15)
   pale=np.clip(np.percentile(L,82),49.,74.)
   dark=unit((pale-L-3.)/(pale-9.))*ramp((pale-L-5.)/8.)*limit
   body=11.+(crop-L[:,:,None])*.86
   if n in (1163,1209):body[:,:,0]+=4.9
   img=rgba(body,dark*factor)
   st.track('DryStamp'+str(i)+'_'+str(n),img,9.88,
      [[k,x,y-.55*(k-n),1.,[1.,.78,.38][k-n],0.] for k in range(a,b+1)])
def build():
 st=Stack(D,FIRST,LAST)
 wet_edges(st);stains(st)
 st.dump('flourish.json')
 print('Dry strokes and reflection passes',len(st.layers))
if __name__=='__main__':build()
