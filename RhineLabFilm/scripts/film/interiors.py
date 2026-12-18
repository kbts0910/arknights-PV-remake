"""Author procedural material maps for the corridor's satin glass and metal.
This module has no input imagery. Generated textures belong to individual surfaces.
"""
import cv2,numpy as np
from timeline import ROOT
A=ROOT/'assets/film/surfaces';A.mkdir(exist_ok=True,parents=True)
rng=np.random.default_rng(4928)
def save(name,img):cv2.imwrite(str(A/(name+'.png')),np.uint8(np.clip(img[:,:,::-1],0,255)),[16,7])
def rgb(c):return np.array(bytes.fromhex(c).hex() and list(bytes.fromhex(c)),dtype='float32')
def gradients(w,h,c):
 global X,Y,U,V,W,H,I
 W,H=w,h;Y,X=np.ogrid[0:h,0:w];X=X.astype('float32');Y=Y.astype('float32')
 U=X/w;V=Y/h;I=np.full((h,w,3),rgb(c),'float32')
def mix(c,a):
 global I
 I+=np.clip(a,0,1)[...,None]*(rgb(c)-I)
def blur(x,y,wx,wy):return np.exp(-.5*((X-x)/wx)**2-.5*((Y-y)/wy)**2)
def ribbon(dist,width):return np.exp(-.5*(dist/width)**2)
def hp(d,a):
 t=np.clip(.5+d/a*.5,0,1);return t*t*(3-2*t)
def rect(x,y,w,h,r=10):
 return hp(X-x,r)*hp(Y-y,r)*hp(x+w-X,r)*hp(y+h-Y,r)
def noise(amp,n,m):
 global I
 I+=amp*cv2.resize(rng.standard_normal((m,n)).astype('float32'),(W,H),interpolation=2)[:,:,None]
def build():
 # Transmitted view in the left satin panel. Bright cladding, louvres
 # and the soft silhouette of a piece of equipment in the adjacent lab.
 global I
 gradients(1560,990,'cfc6be')
 # Satin film is UV-mapped only to the side elevation. Colour and size
 # of the transmitted fittings are independent of the moving camera.
 I+=np.interp(V,[0,.081,.123,.201,.25,.282,.31,.326,.343,.37,.405,.53,.638,.72,.755,.798,.94,1],
              [-22,-16,-14,-28,1,1,-10,4,-4,-5,-2,1,-2,-1,-18,4,17,11]).astype('float32')[...,None]
 noise(1.76,9,10);noise(.9,9,44)
 mix('f8f5ef',.74*ribbon(Y+X*.028-297,9));mix('f6f3ec',.75*ribbon(Y+X*.015-351,5.4))
 mix('988a80',.411*ribbon(Y+X*.014-365,6.35))
 mix('665b52',.17*ribbon(Y-.128*(X-563)-353,4.45)*hp(538-X,74))
 mix('7c6a60',.154*blur(565,378,13.8,19.1))
 mix('867973',.147*blur(1015,351,17,6))
 mix('96877d',.38*blur(1115,429,47,10))
 mix('f7f1e3',.51*rect(449,238,425,10,12))
 mix('948c85',.711*blur(426,107,131,122))
 mix('a79f98',.75*ribbon(Y-207,22))
 mix('f7f2ef',.45*blur(842,44,96,94))
 # The rear cabinet has a narrow ventilation band and a bowed edge.
 bow=((X-738)*.0071)**2
 upper=Y-bow*8.7
 lower=Y-bow*3.6
 def rounded(x,y,w,h,r,v):
  return hp(X-x,r)*hp(v-y,r)*hp(x+w-X,r)*hp(y+h-v,r)
 mix('675e56',.302*rounded(613,431,284,207,19,upper))
 mix('927f74',.47*rounded(472,570,541,155,23,lower))
 mix('d0c4b9',.923*rounded(624,437,260,147,16,upper))
 mix('e6dcd7',.795*rounded(626,447,249,177,17,upper))
 mix('fdfbf5',.81*rounded(739,451,125,157,19,upper))
 mix('9e8d85',.447*rounded(628,451,101,106,12,upper))
 for i in range(4):mix('a0716d',.342*rounded(657,471+i*25,80,7.5,7.24,Y-((X-718)*.042)**2+(X-681)*.091))
 mix('f5e7e6',.587*rounded(808,474,33,72,15,upper))
 mix('cfc3b7',.926*rounded(495,572,492,144,16,lower))
 mix('e6ddd3',.79*rounded(523,575,446,126,22,lower))
 mix('c3aea6',.88*rounded(526,575,95,115,24,lower))
 mix('f7f1ea',.866*rounded(623,558,284,127,21,lower))
 mix('fffdf8',.807*rounded(620,575,279,25,18,lower))
 mix('fff9f2',.832*rounded(612,685,335,11,14,lower))
 mix('fff5f0',.46*blur(682,642,52,67))
 mix('fff4f2',.23*blur(678,691,130,33))
 mix('56473e',.225*ribbon(Y-743,8)*ribbon(X-573,277))
 mix('fffcf5',.68*ribbon(Y-870-X*.012,5))
 mix('fffaf1',.47*blur(626,913,127,111))
 mix('867f7a',.31*blur(1310,324,150,306))
 # The lower edge of the neighbouring stairwell shows through the wall.
 for k in range(5):
  mix('fefaf6',.503*ribbon(Y-586-k*17-X*.006,1.49)*ribbon(X-1248,103))
 mix('8e887f',.226*blur(1194,547,81,9))
 I[:]=cv2.GaussianBlur(I,(0,0),3.85)
 noise(.86,49,100)
 I-=blur(720,640,376,228)[...,None]*3.4
 save('satin',I)
 # Two distinct aluminium laminates. Amber reflections are restricted
 # to the near canopy. The secondary return reflects the door posts.
 gradients(1180,215,'ada5a0')
 noise(3.94,21,6);noise(1.5,32,11)
 mix('777271',.628*ribbon(Y-138,.202*H))
 mix('d7cfc7',.214*ribbon(Y-213,16))
 mix('fffaf5',.127*ribbon(Y-212,7)*ribbon(X-688,80))
 for x,w,b,c in [(37,31,.62,'7f7878'),(82,48,.28,'c3b3ac'),(174,21,.157,'5b5a58'),(263,16,.63,'f9f0e9'),(326,29,.14,'716765'),(543,63,.22,'ded6cc'),(920,33,.45,'676664'),(971,48,.26,'fff9f4'),(1104,52,.26,'626265')]:
  mix(c,b*ribbon(X-x-Y*.011,w))
 for x in (116,163,204,949,1002):
  offset=.16 if x>900 else -.1
  mix('df8c5d',.643*blur(x,113,15,33))
  mix('fead70',.368*ribbon(X-x+offset*(Y-94),7)*ribbon(Y-81,28))
 mix('fff9f7',.5*blur(242,70,12,87))
 mix('ffab78',.35*ribbon(X-970,7))
 mix('645f5c',.21*rect(-120,86,1365,44,14))
 I+=blur(201,90,243,81)[...,None]*14
 I[:]=cv2.GaussianBlur(I,(0,0),5.19)
 noise(1.03,291,61)
 save('canopy',I)
 gradients(886,235,'d5cec7')
 noise(2,22,6);noise(1.27,14,8)
 for x,w,b in [(0,26,-16),(62,24,-6),(116,6,-15),(168,16,-31),(227,8,9),(286,12,-16),(370,22,-7),(451,31,4),(597,14,-25),(693,10,-17),(730,25,-13),(880,34,-5)]:
  I+=b*ribbon(X-x+(x-434)*Y*.000213,w)[...,None]
 mix('fdb583',.343*ribbon(X-779,4.41))
 mix('f9e1c9',.42*blur(159,2,6,93))
 mix('797069',.596*ribbon(X-76,1.4))
 mix('807773',.53*ribbon(X-820,1.34))
 mix('847c78',.263*ribbon(Y-120,5))
 mix('faf4ee',.49*ribbon(Y-184,2.5))
 mix('8f8580',.293*ribbon(Y-200,1.32))
 mix('6e6767',.32*blur(21,98,125,148))
 mix('625c58',.291*blur(807,153,115,128))
 mix('c8bcb4',.64*ribbon(Y-231,6.2))
 I[:]=cv2.GaussianBlur(I,(0,0),2.24)
 noise(.822,289,107);save('soffit',I)
 # Glazed return on the right, showing the side of the exit and its
 # mirrored stair edges at a shallower angle.
 gradients(684,486,'cfc6bd')
 noise(1.76,24,8)
 mix('fffcf5',.86*rect(-21,173,119,235,19))
 mix('6d6563',.576*blur(157,329,18,51))
 mix('8d8784',.53*blur(107,180,39,15))
 mix('fffdf7',.813*ribbon(Y-168,3))
 mix('938e88',.46*ribbon(Y-98-X*.063,11))
 mix('efe8e1',.883*ribbon(Y-106+X*.217,4))
 for y in (33,77,126,144,154):
  mix('7f7a78',.519*ribbon(Y-y,4.7))
 mix('7c746d',.671*ribbon(Y-350+X*.015,1.8))
 mix('fffdfa',.86*ribbon(Y-361-X*.098,2.4))
 for j in range(6):
  mix('ab9f95',.956*ribbon(Y-396-j*17-X*.016,6))
  mix('81776e',.66*ribbon(Y-396-j*17-X*.016,3)*ribbon(X-90,75))
  mix('fff9f4',.976*ribbon(Y-390-j*17-X*.016,1.93))
 mix('534944',.173*blur(188,226,97,239))
 I[:]=cv2.GaussianBlur(I,(0,0),2.27)
 save('foyer',I)
 # Brushed metal for slim reveal profiles, with some directions
 # represented as bevels, not shading lines on neighbouring surfaces.
 gradients(729,256,'d6cfc9')
 noise(4.12,15,3);noise(1.78,21,6);noise(.7,30,58)
 for j in range(21):
  cen=rng.uniform(0,W);z=rng.uniform(-.046,.046)
  I+=(ribbon(X+z*Y-cen,rng.uniform(1.1,32))*rng.uniform(-15,12))[...,None]
 mix('f7f4ed',.55*ribbon(Y-226,3));save('nickel',I)
 gradients(768,384,'d0c7be');noise(4.2,6,6)
 for j in range(14):
  I+=(ribbon(X-rng.uniform(0,W),rng.uniform(1,41))*rng.uniform(-22,24))[...,None]
 mix('514442',.21*blur(368,173,120,86))
 mix('fff8ed',.62*rect(95,219,712,60,18))
 save('chrome',I)
 gradients(1024,116,'0c0609')
 I+=np.interp(V,[0,.14,.24,.74,.88,1],[17,0,1,5,6,22])[...,None].astype('float32')
 mix('bdb3a7',.14*ribbon(X-246,88))
 for x in (0,1024):
  edge=hp(181-abs(X-x),.8)
  mix('564e50',.954*edge*ribbon(Y-97,58))
  mix('cfc6c1',.819*edge*ribbon(Y-82,21)*ribbon(X-x,158))
  mix('f4ede8',.9*ribbon(X-x+(-81 if x==0 else 85),1.68))
 mix('ffad72',.298*ribbon(X-864,8))
 noise(4.1,29,11);save('carbon',I)
 gradients(853,106,'c0b6ae')
 I+=np.interp(V,[0,.06,.12,.22,.33,.47,.65,.79,.86,.94,1],[-32,-13,15,3,5,-16,-46,-22,48,32,-33])[...,None].astype('float32')
 noise(4.75,55,5);noise(3,7,7)
 mix('fffaf2',.464*ribbon(Y-26,9.5))
 mix('736963',.472*ribbon(Y-62,9.45))
 mix('f1eee7',.346*ribbon(Y-37,7)*ribbon(X-394,278))
 mix('fefaf3',.499*ribbon(Y-59,24)*ribbon(X-748,75))
 mix('8d837a',.478*ribbon(X-41,56))
 mix('f8f4f1',.352*ribbon(X-124,6))
 mix('766966',.291*ribbon(X-819,6))
 save('travertine',I)
if __name__=='__main__':build()
