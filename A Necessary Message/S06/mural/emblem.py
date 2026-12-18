"""The same crest in silver and in negative ink. Letter groups are independent punches."""
from lead import *
import grain
def crown():
 a=support('Crown').copy();x,y=coords('Sight',RECT['Crown'])
 low,m,high=[q.astype(U)/255. for q in cv.split(load('Crown_coverage.png'))]
 # Hairline prongs are too fine for a temporal median alone.
 shift=np.abs(x-960.)
 tips=(np.minimum(high,mirrored(high))*.72+high*.28)*fade(y,259.,206.)*fade(shift,65.,96.)*fade(shift,170.,128.)
 tips*=fade(y,137.,161.)
 a=np.maximum(a,tips*.76)
 a*=1.-fade(shift,290.,322.)*fade(y,255.,207.)
 a*=1.-fade(shift,35.,11.)*fade(y,440.,499.)
 return crisp(clip((a-.015)*1.14),.46)
def counter():
 # Bilateral evidence from the unoccluded broad view, then fill the top strokes
 # under TOMORROW'S by moving the previous shot's matrix up by 213 pixels.
 x,y=np.meshgrid(np.arange(150,850,dtype=U),np.arange(132,888,dtype=U))
 v=load('counter_pair.png');m=v[:,:,0].astype(U)/255.
 # The crest is fixed in screen space. The torso moves behind the frame.
 proof=crown()
 wing=warp(proof,move(-150.,128.-213.-132.),(700,756))
 left=fade(x,722.,651.)*fade(y,471.,445.)
 contours=fade(cv.dilate(wing,None,iterations=7),.016,.22)
 evidence=fade(y,173.,361.)
 foil=(evidence*m+(1.-evidence)*wing)*contours*left
 # The two side strips narrow at the waist. Keep the tiny dry brush holes.
 gate=shape('M556 312 Q602 326 606 227 L639 202 659 243 669 339 829 179 835 245 705 354 686 412 696 525 712 664 793 825 703 835 632 752 606 617 579 590 556 504 589 448 570 438 526 392 529 340Z',where=(150,132),size=(700,756),feather=10.)
 skirt=m*gate
 a=np.maximum(foil,skirt)
 a=np.maximum(a,m*fade(y,235.,305.)*fade(y,449.,432.)*fade(x,602.,523.)*contours)
 a*=fade(y,830.,759.)
 a=crisp(clip((a-.015)*1.08),.23)
 full=np.zeros((756,1920),U);full[:,150:850]=a
 full=np.maximum(full,mirrored(full))
 return full
def title(label):
 a=support(label).copy()
 x,y=coords('Song',RECT[label])
 if label=='Tomorrow':
  p=load('salt2316.png',0).astype(U)/255.
  imprint=warp(p,move(0.,gap('Song',2316,label)),(1920,379),True)
  clear=fade(x,1060.,980.)+fade(x,1320.,1440.)
  # The first exposure alone reveals the clipped flourishes.
  top=fade(y,157.,125.)*clear
  a=a*(1.-top)+imprint*top
  a*=fade(y,49.,85.)
  a*=1.-fade(y,137.,95.)*fade(x,1060.,1166.)*fade(x,1401.,1350.)
  a*=1.-fade(x,993.,1068.)*fade(x,1160.,1107.)*fade(y,339.,312.)*fade(y,287.,325.)*.53
  a*=keep_components(a,.141,19)
 else:
  a*=1.-fade(x,1260.,1313.)*fade(y,768.,743.)
  a*=fade(y,693.,729.)
 a=crisp(clip((a-.022)*1.1),.42)
 return a
def split(p,tag,z,a,l,t,splitpoints,ks,colour=INK,**extra):
 for j,(x0,x1) in enumerate(zip(splitpoints,splitpoints[1:])):
  cut=a[:,x0-l:x1-l]
  ink=paint(colour,cut)
  name=tag+'_'+str(j+1).zfill(2)
  img=save(name,ink)
  keys=[key(n,x0+x,t+y,1.,opacity) for n,x,y,opacity in ks]
  p.place(name,img,z+.012*j,keys,**extra)
def compose():
 p=Plan()
 a=grain.silver(crown())
 ks=[(n,.0,gap('Sight',n,'Crown'),1.) for n in interval('Sight')]
 split(p,'Silver_crest',14.,a,0,128,[0,564,1357,1920],ks,screen='silver')
 dump('silver_master',u8(255*a))
 guard=save('Sight_Upright',paint(INK,die('Sight','Blade')))
 l,t,w,h=bounds_gate('Sight','Blade')
 poses=[key(n,l,t+gap('Sight',n,'Blade')) for n in interval('Sight')]
 p.place('Sight_Upright',guard,14.46,poses,screen='blade')
 # Same small typeset caption, with the central gap wider beneath the blade.
 line=phrase()
 for j,(x0,x1) in enumerate([(643,959),(959,1279)]):
  word='Lyric_'+('Call' if j==0 else 'Answer')
  tex=save(word,paint(INK,line[:,x0-643:x1-643]))
  d=-42. if j==0 else 45.
  frames=[key(n,x0+d,506.+gap('Sight',n,'Line'),1.,.93) for n in interval('Sight')]
  p.place('Sight_'+word,tex,14.3,frames,screen='words')
  p.expose('Song_'+word,tex,14.3,2316,2415,x0,330,screen='words')
 a=grain.ringgrain(counter())
 dump('black_master',u8(255*a))
 east=fade(np.arange(1920,dtype=U),1286.,1485.)
 a*=1.-.384*east[None]
 split(p,'Black_crest',12.,a,0,132,[0,520,958,1400,1920],[(2316,0.,0.,.978),(2415,0.,0.,.978)],[33,26,23],screen='negative')
 foot=save('Low_engraving',paint([30,26,23],grain.lower_ring()))
 p.expose('Low_engraving',foot,12.09,2316,2415,520,697,a=.964,screen='negative')
 ks=[(n,0.,0.,op) for n,op in [(2316,.24),(2317,.34),(2320,.31),(2324,.20),(2328,.12),(2336,.049),(2345,.013),(2362,0.)]]
 split(p,'Black_exposure',12.3,a,0,132,[0,960,1920],ks,[118,100,97],screen='negative')
 for label,edge in [('Tomorrow',[0,188,390,646,838,1034,1214,1403,1666,1728,1920]),('Song',[427,733,956,1174,1493])]:
  a=grain.titlepress(title(label),433 if label=='Song' else 432);l,t,r,b=RECT[label]
  dump(label+'_master',u8(255*a))
  ks=[(n,0.,gap('Song',n,label),1.) for n in interval('Song')]
  split(p,label+'_punch',16.,a,l,t,edge,ks,screen=label)
  for n,steps in [(2317,[11,23,34,46,57]),(2318,[6,12,18,25,32]),(2319,[4,8,12,16]),(2321,[3,6,10]),(2322,[2,4,7]),(2324,[2,3])]:
   sign=1 if label=='Tomorrow' else -1
   smear=grain.echo(a,[sign*q for q in steps],n)
   ink=label+'_Wake_'+str(n)
   asset=save(ink,paint(INK,smear))
   last=n+int(n in [2319,2322,2324])
   p.expose(ink,asset,15.73,n,last,l,t+gap('Song',n,label),a=.93,screen='echo')
 for n,steps in [(2260,[3,8,13,19,22]),(2261,[4,8,12]),(2262,[2,5,8]),(2263,[2,4,6])]:
  plate=grain.echo(grain.silver(crown()),steps,n)
  tag='Silver_Wake_'+str(n)
  p.expose(tag,save(tag,paint(INK,plate)),13.85,n,n+int(n==2263),0,128+gap('Sight',n,'Crown'),a=.85)
 p.finish('emblem')
if __name__=='__main__':compose()
