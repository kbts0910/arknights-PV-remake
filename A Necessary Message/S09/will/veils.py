"""Shared edge ornaments and the signature mask."""
from tint import *
sys.path.insert(0,str(PROJECT))
from Studio.layers import Scene,state
def scene(tags,origin=0,height=H,bg=0):
 data=[D/(q+'.json') if type(q)==str else q for q in tags]
 return Scene(data,origin=origin,h=height,bg=bg)
def remap_keys(obj,origin,limit=None):
 z=dict(obj);z['z']=float(origin)
 z['keys']=[row[:] for row in obj['keys'] if limit is None or row[0]<=limit]
 return z
def borrow():
 # Share the physical ornament with the previous shot, including the
 # held exposure. No rescaling or duplicate bitmap is necessary here.
 p=Plan()
 lines=json.loads((D.parent/'caravan'/'shared.json').read_text(encoding='utf8'))['layers']
 items=[o for o in lines if o['keys'][0][0]>=START]
 assert len(items)==80
 for item in items:
  z={91:13.5,137:18.81,138:18.82}[item['z']]
  obj=remap_keys(item,z)
  obj['role']='white_lace' if item['z']==91 else 'march'
  assert (PROJECT/obj['file']).is_file()
  p.layers.append(obj)
 p.finish('shared')
SCOPE=(1190,132,1920,948)
def register_mark():
 # Detect the warm, high-contrast line pass, not the white version where it
 # crosses the coat. The mask is also used to fill the rear sentry's legs.
 base=frame(3588)[box(SCOPE)]
 curr=frame(3592)[box(SCOPE)]
 b,g,r=[U(x) for x in cv.split(base)]
 x,y=rectmap(SCOPE)
 # Guided envelope around the four main strokes and their overshoot.
 sweep=('M1336 293 C1307 292 1374 391 1475 486 C1598 618 1707 710 1767 727 Q1785 731 1759 706')
 leading='M1333 290 C1446 330 1572 440 1635 522'
 spike='M1552 530 L1584 326 1604 564 1582 636'
 cross='M1291 644 C1485 531 1690 471 1775 413'
 tail='M1400 966 L1819 147'
 shape0=shape(sweep,leading,spike,cross,tail,where=SCOPE[:2],size=(730,816),stroke=106,feather=4.)
 around=shape('M1542 482 L1777 292 1856 169 1795 322 1710 463 1590 576 1541 519Z',where=SCOPE[:2],size=(730,816),feather=5.)
 space=np.maximum(shape0,around)
 # Keep the full amber script for the introduction and the thin grain.
 ink=fade(r-b,16.,85.)*fade(g-b,10.,45.)*fade(r,139.,207.)
 tilt=fade(g,218.,171.)
 alpha=ink*tilt*space
 change=gray(cv.absdiff(curr,base))
 alpha*=.27+.73*fade(change,6.,34.)
 # Edge of the red robe should be kept out of the handwriting.
 alpha*=1.-fade(x,1386.,1350.)*fade(y,337.,382.)*fade(y,512.,455.)
 # A colour pass over the white material also uses a thin warm fringe.
 press=alpha.copy()
 full=press.copy()
 phrase=(y>520)&(y<562)&(x>1210)&(x<1822)
 full[phrase]=1.
 cover=cv.dilate(np.uint8(full>.055),None,iterations=6)
 put(QA/'mark_zone.png',cover*255)
 put(QA/'mark_seed.png',u8(press*255.))
 dump('signature_seed',np.hstack([base,cv.cvtColor(u8(press*255.),cv.COLOR_GRAY2BGR)]))
 grid(base,'signature_grid',SCOPE,50,920)
@lru_cache(1)
def cover():return load('mark_zone.png',0)
@lru_cache(1)
def seed():return U(load('mark_seed.png',0))/255.
@lru_cache(1)
def shared_scenes():return scene(['shared'],132,816,0),scene(['shared'],132,816,255)
def occlusion(n,v):
 a=np.zeros((H,W),np.uint8);a[:134]=255;a[946:]=255
 if n<3588:
  low,high=shared_scenes()
  p=low.render(n);q=high.render(n)
  beta=255-cv.subtract(q[:,:,1],p[:,:,1])
  system=np.uint8(beta>8)
  b,g,r=[U(t) for t in cv.split(v[132:948])]
  y=np.arange(132,948)[:,None]
  warm=(r-b>46.)&(r>152.)&(g<209.)&(g-b>5.)&(r-g>23.)&(y>501)
  system[warm]=1
  a[132:948]=np.maximum(a[132:948],255*cv.dilate(system,None,iterations=3))
 else:
  a[box(SCOPE)]=np.maximum(a[box(SCOPE)],cover())
 return a
def main():
 borrow();register_mark()
if __name__=='__main__':main()
