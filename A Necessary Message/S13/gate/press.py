"""Assemble the four animated type blocks, the two words, their ornaments
and the specular sheen. Each group has its own placement control."""
from .printer import *
SETTINGS=D/'print.json'
def plate_parts(n,name,x,y,plate):
 if name!='Seal':
  yield name,x,y,plate
  return
 # The arabesques remain clear of the title even though they are printed
 # in the same two inks. Work in a slowly contracting register.
 h,w=plate.shape[:2]
 v,u=np.indices((h,w),dtype='float32')
 dx,dy=(16,17) if n in (4858,4859) else (6,6) if n==4860 else (0,0)
 x0=u+x-960.-dx
 y0=v+y-408.-dy
 # The line contains high ascenders and a swash below the O.
 border_top=np.interp(x0,[-490,-411,-358,-307,-247,-163,-104,129,221,292,326,373,411],[-86,-75,-38,-32,-66,-67,-96,-96,-54,-31,-36,-60,-64])
 border_foot=np.interp(x0,[-422,-345,-307,-277,-227,-171,-89,0,107,221,266,304,337,400], [73,53,50,47,87,72,80,73,75,65,53,43,54,74])
 top=y0<border_top
 bottom=y0>border_foot
 centre=~(top|bottom)
 for id,test in [('Crest_W',top&(x0<-155)),('Crest',top&(np.abs(x0)<=155)),('Crest_E',top&(x0>155)),
   ('Tomorrow',centre&(x0<219)),('Song',centre&(x0>=219)),('Foot_W',bottom&(x0<-155)),('Foot',bottom&(np.abs(x0)<=155)),('Foot_E',bottom&(x0>155))]:
  al=plate[:,:,3]*test.astype('uint8')
  card,l,t=crop(plate,al)
  card=card.copy()
  card[:,:,3]=al[t:t+card.shape[0],l:l+card.shape[1]]
  yield id,x+l,y+t,card
def specular(plate):
 # Identify streaks of soft focus within an otherwise sharp letter.
 # Thin, fully focused terminals stay on the solid printing plate.
 d=plate[:,:,3].astype('float32')/255.
 core=c.GaussianBlur(ease(d,.73,.95),(0,0),4.)
 blur=c.GaussianBlur(ease(d,.08,.36)*(1.-ease(d,.64,.93)),(0,0),4.)
 gloss=ease(blur-core*.73,.18,.5)*.81
 a=d*gloss
 b=(d-a)/np.maximum(1.e-4,1.-a)
 flat=plate.copy();flat[:,:,3]=u8(255.*b)
 sheen=plate.copy();sheen[:,:,3]=u8(255.*a)
 return flat,sheen
def controls():
 if not SETTINGS.exists():
  s={'offsets':{k:[0,0,1.,1.,0.] for k in WORDS+['Crest_W','Crest_E','Crest','Tomorrow','Song','Foot_W','Foot_E','Foot']},'sheen':1.}
  SETTINGS.write_text(json.dumps(s,indent=1))
 return json.loads(SETTINGS.read_text())
def place(st,n,end,name,x,y,card,ctrl):
 dx,dy,s,alpha,angle=ctrl['offsets'][name]
 h,w=card.shape[:2]
 M=c.getRotationMatrix2D((.5*w,.5*h),angle,s)
 for code,im,z in zip(('Face','Specular'),specular(card),(31.,33.)):
  if im[:,:,3].max()<5:continue
  a,l,t=crop(im,im[:,:,3])
  shifted=M@np.array([l,t,1.])+np.array([x+dx,y+dy])
  if code=='Specular':alpha*=ctrl['sheen']
  path=save(INK/f'{name}_{code}_{n}.png',a)
  st.still(f'{name}_{code}_{n}',path,z,n,end,*shifted,alpha=alpha,s=s,angle=angle)
def printworks(start,end):
 sc=setup_scene(('clouds','masonry','traveller','light'))
 st=Stack(D,start,end-1);ctrl=controls()
 for n in range(start,end):
  if n in (4834,4859,4883):continue
  if n>=4886:break
  parts,dst=flatten(n,sc)
  for name,x,y,card in parts:
   for label,left,top,im in plate_parts(n,name,x,y,card):
    place(st,n,n if n==4884 else repeat(n),label,left,top,im,ctrl)
  if n%4==0:print(n,len(st.layers),flush=True)
 st.dump(f'set_{start}.json')
if __name__=='__main__':printworks(*map(int,sys.argv[1:]))
