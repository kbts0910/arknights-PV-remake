"""Typesetter for the black THE BATTLES, RAGE and pen over the close sweep."""
from pigment import *
from registry import BLOCKS
BLACK=(591,0,1379,976)
WHITE=(17,0,337,811)
SMALL=(1216,279,1479,618)
TEST=[4333,4336,4339,4341,4344,4348,4351,4353,4356,4358,4361,4364,4366,4368,4372,4375]
@lru_cache(1)
def registry():
 table=np.loadtxt(str(QA/'inkmotion.csv'),delimiter=',')
 return {int(row[0]):dict(zip(BLOCKS,row[1:].reshape(-1,3))) for row in table}
def offset(n,name):
 d=registry()[freeze(n)]
 x,y,c=d[name]
 x=.55*np.median([d[v][0] for v in ('the','battle','orbit','tail')])+.45*x
 if name=='battle' and n==4328:x,y=16.9,-169.8
 if name=='battle' and n==4329:x,y=16.5,-69.
 if name=='rage' and n==4338:x,y=9.9,-108.
 if name=='rage' and n==4339:x,y=9.2,-88.
 if name in ('orbit','tail','mark') and c<.19:x,y=d['the'][0],.1
 return float(x),float(y)
def allocations(rect):
 x,y=rectmap(rect)
 # The spur, two inky blots and diagonal under the titles.
 spur=silhouettes([
 (24,['M641 676 L729 570 856 427 1028 218 1077 131',
  'M855 313 L857 570']),
 (74,['M856 408 L857 446']),
 (42,['M721 576 L730 571'])],rect,1.5)
 orbit=silhouettes([
 (39,['M703 -16 Q691 62 787 96','M781 173 Q879 84 919 -7 809 83 781 173',
  'M859 19 L854 98','M912 55 L917 -7','M961 59 L962 -12',
  'M776 0 L836 -8','M823 62 L1071 119 1219 -16',
  'M906 101 L911 180','M878 74 L1062 124 L1198 241 1301 363']),
 (63,['M967 -19 Q1037 52 1081 118'])],rect,1.2)
 t=band(x,1117.,1330.,6.)*band(y,0.,430.,8.)
 s=band(x,906.,1123.,8.)*band(y,121.,939.,10.)
 return {'the':t,'battle':s,'orbit':orbit,'tail':spur}
def solve_masters():
 sc=scene(['sweep'])
 maps=allocations(BLACK)
 records={k:[] for k in [*maps,'rage','mark']}
 for n,img in grab(TEST):
  base=sc.render(n)
  s,w=tone(base[box(BLACK)],img[box(BLACK)])
  for tag,space in maps.items():
   records[tag].append((offset(n,tag),s,w))
  if n>=4343:
   for tag,bounds in [('rage',WHITE),('mark',SMALL)]:
    s,w=tone(base[box(bounds)],img[box(bounds)],True)
    records[tag].append((offset(n,tag),s,w))
  print('sample',n,flush=True)
 reps={}
 for tag,members in records.items():
  g=pools(members,members[0][1].shape)
  if tag in maps:g*=maps[tag]
  if tag=='rage':g*=window(WHITE,57,95,284,761,8.)
  if tag=='mark':
   g*=(window(SMALL,1269,322,1281,574,4.)+window(SMALL,1321,313,1419,333,4.)+window(SMALL,1315,400,1341,427,4.))
  reps[tag]=g
  put(QA/('relief_'+tag+'.png'),u8(g*255.))
 dump('black_relief',cv.cvtColor(u8(255.-255.*np.maximum.reduce([reps[k] for k in maps])),cv.COLOR_GRAY2BGR))
 dump('silver_relief',cv.cvtColor(u8(255.*reps['rage']),cv.COLOR_GRAY2BGR))
 dump('small_relief',cv.cvtColor(u8(255.*reps['mark']),cv.COLOR_GRAY2BGR))
@lru_cache(None)
def guide(tag):return U(load('relief_'+tag+'.png'))/255.
def blackpress(plan,n,base,img):
 masks=allocations(BLACK)
 templates=[];admits=[]
 x,y=rectmap(BLACK)
 for tag in masks:
  shift=offset(n,tag)
  k=shifted(guide(tag),shift)
  tol=7 if tag not in ('tail','orbit') else 9
  s=contour(k,tol)
  if tag=='battle' and n<=4333:
   s=np.maximum(s,window(BLACK,909+shift[0],max(0.,75+shift[1]),1126+shift[0],min(964.,975+shift[1]),8.))
  if tag=='the' and n<=4333:s=np.maximum(s,window(BLACK,1115+shift[0],0.,1330+shift[0],436+shift[1],9.))
  if tag in ('tail','orbit'):s=np.maximum(s,shifted(masks[tag],shift)*.76)
  templates.append(k)
  admits.append(s)
 under=base[box(BLACK)];value=img[box(BLACK)]
 cov=np.maximum.reduce(templates)
 ok=np.maximum.reduce(admits)
 # The head of the large T is almost graphite while the lower S is a
 # warmer blue-black. Fit sparsely distributed, fully closed ink cores.
 col0=U([34.,28.,23.])
 q=U(gray(value))
 choice=(fade(cov,.72,.91)*fade(q,77.,49.))
 if n<=4333:choice=np.maximum(choice,fade(q,38,20)*ok)
 m=cv.erode(choice,None,iterations=1)
 color=palette(value,m,col0,(17,23),[13.,11.,8.],[74.,61.,51.])
 alpha=print_ink(under,value,cov,ok,palette0=color,pre=.17)
 # Beyond the support of the stencil only full black ink may contribute.
 strong=fade(q,121.,56.)*fade(U(gray(under))-q,4.,24.)
 cross=fade(cov,.014,.19)
 alpha*=.78+.22*np.maximum(strong,cross)
 # Assign crossings, not rectangular crops, to the four print plates.
 # The vector curtain protects the narrow shafts from passing stems.
 dx,_=offset(n,'the')
 a0=band(x,1117.+dx,1333.+dx,3.)*band(y,0,441,2.)
 dx,dy=offset(n,'battle')
 a1=band(x,904.+dx,1116.+dx,4.)*band(y,max(0.,100+dy),959+dy,3.)
 weights=[]
 for i,(s,c) in enumerate(zip(admits,templates)):
  w=c+.25*s
  if i<2:w+=.24*[a0,a1][i]
  if i==2:w+=.18*fade(y,250.,40.)*s
  if i==3:w+=.33*fade(x,930.,866.)*s
  weights.append(w)
 owner=np.argmax(weights,axis=0)
 for i,label in enumerate(['THE','BATTLES','Comet','Spur']):
  mark(plan,'A.Ink.'+label,n,13.+i*.15,BLACK,color,alpha*(owner==i),'black_ink' if i>1 else 'title')
def whitepress(plan,n,base,img):
 if n<4338:return
 under=base[box(WHITE)];value=img[box(WHITE)]
 k=shifted(guide('rage'),offset(n,'rage'))
 s=contour(k,6)
 if n<=4341:s=np.maximum(s,window(WHITE,55,0.,303,769,7.))
 col=U([248.,248.,252.])
 q=U(gray(value))
 a=print_ink(under,value,k,s,True,col)
 a*=np.maximum(fade(k,.012,.15),fade(q,118.,212.))
 mark(plan,'A.Silver.RAGE',n,14.6,WHITE,col,a,'title')
def fine(plan,n,base,img):
 under=base[box(SMALL)];value=img[box(SMALL)]
 shift=offset(n,'mark')
 k=shifted(guide('mark'),shift)
 s=contour(k,4)
 x,y=rectmap(SMALL);x-=shift[0];y-=shift[1]
 fine=band(x,1267.,1284.,3.)*band(y,320.,577.,4.)
 index=band(x,1317.,1421.,5.)*band(y,313.,335.,4.)+band(x,1315.,1345.,6.)*band(y,397.,428.,5.)
 s=np.maximum(s,fine+index)
 col=U([247.,249.,254.])
 a=print_ink(under,value,k,s,True,col,pre=.17)
 a*=np.maximum(fade(k,.012,.18),fade(U(gray(value)),127.,208.))
 for i,(tag,sel) in enumerate([('Motto',x<1300),('Seal',x>=1300)]):
  mark(plan,'A.Silver.'+tag,n,14.8+i*.02,SMALL,col,a*sel,'fine_print')
def build(a,b,out):
 names=['sweep','glints'] if b<4376 else ['sweep','glints','march','air']
 sc=scene(names);plan=Plan()
 for n,v in grab(samples(range(a,b+1))):
  base=sc.render(n)
  blackpress(plan,n,base,v)
  whitepress(plan,n,base,v)
  fine(plan,n,base,v)
  if n%3==0:print('strife',n,flush=True)
 plan.finish(out)
if __name__=='__main__':
 if len(sys.argv)==1:solve_masters()
 else:build(int(sys.argv[1]),int(sys.argv[2]),sys.argv[3])
