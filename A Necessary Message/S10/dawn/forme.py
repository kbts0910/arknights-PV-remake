"""Re-engrave two matrices from aligned, masked typographic impressions.
Only two static stencils survive: chalk on black and madder on yellow."""
from .sky import *
LETTER=D/'type'
LETTER.mkdir(exist_ok=True)
def foreground(n):
 # Pre-animation study. Flatten paper, clouds and birds under the inscription.
 if n<3712:return np.full((816,1920,3),9,'uint8')
 return underlying().render(n)
@lru_cache(1)
def underlying():return Scene([SHADE/'layers.json',AERIAL/'layers.json'])
def photo(n):
 a=aligned(frame(n),n).astype('float32')
 b=aligned(foreground(n),n).astype('float32')
 return b,(a-b) if n<3712 else (b-a)
def neutral(n):
 b,d=photo(n)
 if n<3712:return unit(d[:,:,1]/237.)
 bl,g,r=c.split(d)
 v=np.sqrt(np.maximum(0.,1.09*g*g+.42*bl*bl+.51*r*r))
 positive=(g+.35*r+.09*bl)>4.
 v*=positive
 # Estimate the base colour from the closest thick downstroke.
 ones=np.ones((35,35),'uint8')
 q=c.GaussianBlur(v,(3,3),.45)
 hi=c.dilate(q,ones)
 hi=c.GaussianBlur(hi,(0,0),4.)
 # Remove slowly varying illumination errors and wandering background texture.
 return unit((v-6.)/np.maximum(76.,hi-6.))
def matrix():
 negatives=[3762,3779,3793,3804,3810,3817,3822,3831,3839,3845,3851,3857,3863,3869,3874,3879]
 samples=[]
 for n in negatives:
  samples.append(u8(neutral(n)*255.))
  print(n,flush=True)
 a=np.stack(samples);del samples
 # Multiple independent strikes recover dry wisps that disappear on some exposures.
 level=np.partition(a,[6,10,12,13],axis=0)[[6,10,12,13]].astype('float32')/255.
 base=level[0]*.22+level[1]*.39+level[2]*.29+level[3]*.1
 Y,X=np.indices((H,W),'float32');X+=X0
 # Remove moving silhouettes outside the silhouette's expected support.
 m=block('night')
 e=c.dilate(np.maximum(block('cut'),m),np.ones((29,29),'uint8'))
 tails=((Y<95)|(Y>712))&((np.abs(X-842.)<86)|(np.abs(X-1082.)<86))
 hot=(X>=500)&(X<1410)&(Y>220)&(Y<592)
 shell=unit((e-.035)*5.2);shell[tails]=1.
 cutoff=(X<382)|(X>1542)
 shell[cutoff]=0.
 base=unit((base-.065)*1.115)
 opening=c.GaussianBlur(base,(5,5),.86)
 base=unit(base*1.29-opening*.29)
 day=base*shell
 # A light backing to the thinnest serifs; sharpen the grid in the outer flames.
 day[hot]=.88*day[hot]+.12*block('cut')[hot]
 white=np.stack([u8(neutral(n)*255.) for n in range(3692,3707)])
 p=np.partition(white,[6,11,13],axis=0)[[6,11,13]].astype('float32')/255.
 night=unit(p[0]*.21+p[1]*.49+p[2]*.3)
 night=unit(night*1.11-c.GaussianBlur(night,(5,5),.88)*.11)
 for item in [day,night]:
  tidied=c.connectedComponentsWithStats((item>.085).astype('uint8'))
  area=tidied[2][:,c.CC_STAT_AREA]
  item[area[tidied[1]]<4]=0.
  item[item<.031]=0.
  item[cutoff]=0.
 save(FORMS/'Mad.png',u8(day*255.))
 save(FORMS/'Chalk.png',u8(night*255.))
 save(Q/'typebase.jpg',u8(np.vstack([night,day])*255.))
 save(Q/'madder.jpg',u8(day*255.))
 # Store one editable cut for every word, initial, and outer quadrant.
 masks=map_().copy()
 # The horizontal arms of the ornaments cross the initials at their serifs.
 # Move those tips into the same groups as the scrolls, for clean editing.
 for target,flag in [(1,(X<784)&(Y<309)&(X<649)),(2,(X>1282)&(Y<310)),(3,(X<620)&(Y>517)),(4,(X>1320)&(Y>524))]:
  masks[flag]=target
 save(FORMS/'labels.png',masks)
 names=list(json.loads((FORMS/'parts.json').read_text()))
 for name,im in [('Chalk',night),('Mad',day)]:
  members={}
  for j,key in enumerate(names,1):
   crop=u8(im*(masks==j)*255.)
   x,y,w,h=c.boundingRect(crop)
   if not w:continue
   save(FORMS/name/f'{key}.png',crop[y:y+h,x:x+w]);members[key]=[j,x,y,w,h]
  (FORMS/name/'layout.json').write_text(json.dumps(members,indent=1),encoding='utf8')
if __name__=='__main__':matrix()
