"""The white knuckles of the second exposure open before its carmine wash.
Apply local opacity envelopes to the existing independent shapes.
Does not sample the film. The last digit of each envelope is F3332."""
from Studio.layers import *
D=ROOT/'S09/rain'
A=D/'art/relight'
# Absolute opacity for diffuse red, hot white, and reflected half tones,
# respectively. Percent of the original paint, F3325–3332.
LIGHT={
 'Near.Palm':[[0,2,3,6,14,32,58,86],[2,5,8,14,26,48,71,87],[0,2,4,8,19,35,54,74]],
 'Near.Thumb':[[0,2,3,8,14,33,59,82],[3,8,15,28,47,68,84,95],[0,2,4,7,12,27,48,77]],
 'Right.Heel':[[0,0,1,3,7,15,32,58],[3,8,13,21,34,50,72,86],[0,1,2,4,8,17,32,61]],
 'Right.Index':[[2,6,13,27,47,69,83,93],[4,11,25,40,56,73,87,94],[0,1,3,6,12,26,46,69]],
 'Right.Thumb':[[1,2,4,8,17,31,55,78],[8,19,35,54,70,83,92,97],[0,1,3,6,10,21,39,66]],
 'Crest.Ruffle':[[4,10,15,24,30,36,48,66],[2,7,13,24,40,57,74,90],[3,7,12,21,29,34,45,64]],
 'Crest.Fist':[[0,0,0,0,1,3,7,34],[0,3,8,21,37,54,72,87],[1,2,4,7,10,13,23,48]],
 'Sleeve.Rim':[[79,49,31,18,10,6,3,1],[51,12,6,3,2,1,1,0],[84,55,31,16,8,4,2,1]],
 'Sleeve.Lapel':[[73,51,33,21,13,8,4,1],[68,46,32,19,12,7,4,1],[78,55,36,23,13,8,4,1]]}
def ease(x):
 a=unit(x);return a*a*(3.-2.*a)
def expose(t,im,tag,n):
 # Preserve the original shape and opaque cuff in the overlap. A diffuse
 # reflection is held back while the fingernails have already caught light.
 b,g,r=map(lambda v:v.astype('float32'),c.split(im[:,:,:3]))
 hi=ease((g-66.)/83.)
 carmine=ease((r-100.)/71.)
 pigment=ease((r-28.)/38.)
 R,W,H=(row[n-3325]*.01 for row in LIGHT[tag])
 if tag.startswith('Sleeve'):
  h=H+(W-H)*hi
  alpha=t+(h-t)*ease((r-49.)/56.)
 else:
  h=H+(R-H)*carmine
  target=h+(W-h)*hi
  alpha=t+(target-t)*pigment
 # Falloff under the bright glints on the lit hand.
 if tag=='Near.Palm':
  y,x=np.indices(alpha.shape,'float32')
  cover=ease((212.-x)/105.)*ease((y-182.)/83.)
  alpha*=1.-cover*.16*ease((3333.-n)/3.)
 out=im.copy()
 i=n-3325
 if tag=='Near.Palm':
  # Light first touches the tips, then broadens over the back of the hand.
  # The ring finger is hidden behind a left-to-right moving cast shadow.
  mx=np.array([108.,107.,103.,99.,86.,75.,58.,38.])[i]
  width=21. if n<=3329 else 25.
  edge=ease((x+.149*(y-135.)-mx+width*.60)/width)
  wrap=ease((x+.34*y-141.)/21.)*ease((189.-y)/58.)
  wrist=ease((y-106.)/42.)*ease((173.-x)/43.)
  keep=(1.-wrist*.8)+wrist*.8*edge
  lights=np.array([.095,.188,.276,.45,.65,.82,.924,.98])[i]
  tip=unit(hi*wrap)
  alpha+=(lights-alpha)*tip
  bright=ease((x-138.)/38.)*ease((179.-y)/57.)*pigment
  active=np.array([.035,.075,.151,.26,.43,.66,.834,.944])[i]
  alpha+=(active-alpha)*bright
  alpha*=keep
  # Brightest spot tracks the diffuse reflection inside the palm.
  wet=ease((y-191.)/63.)*ease((348.-y)/64.)*ease((x-127.)/66.)*ease((287.-x)/52.)
  val=[0.,.0,.016,.052,.148,.435,.763,.945][i]
  alpha+=(val-alpha)*wet*pigment
  shadow=ease((199.-x)/84.)*ease((y-171.)/47.)*ease((334.-y)/57.)
  alpha*=1.-shadow*ease((3333.-n)*.4)*.66
  # The thumb has its own clean specular shape. Avoid a second hit here.
  alpha*=1.-.52*ease((x-215.)/44.)*ease((y-167.)/68.)*ease((3333.-n)*.38)
 if tag.startswith('Near.'):
  # Early highlights are silver with a hint of cyan.
  frost=ease((3330.-n)/3.)*hi*.88
  target=np.array([245.,249.,172.],'float32')
  out[:,:,:3]=u8(im[:,:,:3]+(target-im[:,:,:3])*frost[:,:,None])
  if tag=='Near.Thumb':
   alpha=alpha+(np.array([.042,.11,.234,.385,.57,.77,.904,.971])[i]-alpha)*hi
 if tag=='Right.Thumb':
  alpha=alpha+(np.array([.065,.11,.23,.34,.55,.74,.86,.96])[i]-alpha)*hi
 out[:,:,3]=u8(im[:,:,3].astype('float32')*alpha)
 return out
def retime(row):
 prefix=row['name'].rsplit('_',1)[0]
 if prefix not in LIGHT:return [row]
 k=row['keys'];a,b=k[0][0],k[-1][0]
 if b<3325 or a>3332:return [row]
 mats=read(ROOT/row['file']);parts=[]
 def span(first,last,post):
  if first>last:return
  seq=sorted(set([first,last]+[key[0] for key in k if first<=key[0]<=last]))
  keys=[[f,*state(k,f)] for f in seq]
  parts.append({**row,'name':row['name']+post,'keys':keys})
 span(a,3324,'_darkroom')
 for n in range(max(3325,a),min(3333,b+1)):
  pose=state(k,n);opacity=pose[3];pose[3]=1.
  image=expose(opacity,mats,prefix,n)
  name=f'{prefix}_Light_{n}'
  path=save(A/(name+'.png'),image)
  parts.append({**row,'name':name,'keys':[[n,*pose]],'file':path.relative_to(ROOT).as_posix()})
 span(3333,b,'')
 return parts
def lightpass(info):
 return {**info,'layers':[piece for row in info['layers'] for piece in retime(row)]}
def patch(commit=False):
 p=D/'layers.json'
 before=json.loads(p.read_text(encoding='utf8'))
 assert not any('_Light_3329' in q['name'] for q in before['layers'])
 adjusted=lightpass(before)
 path=D/('layers.json' if commit else 'impressions.json')
 path.write_text(json.dumps(adjusted,ensure_ascii=False),encoding='utf8')
 print('Exposure curves',len(adjusted['layers']),flush=True)
def compare():
 a=Scene([D/'layers.json'],0,1080)
 b=Scene([D/'impressions.json'],0,1080)
 strips=[]
 for n,q in grab(range(3324,3335),False):
  l=a.render(n);r=b.render(n)
  v=np.s_[440:894,766:1340]
  def values(b):return '%.3f / %.3f'%(c.absdiff(q,b).mean(),c.absdiff(q[v],b[v]).mean())
  print(n,values(l),'->',values(r),flush=True)
  if 3325<=n<=3332:
   piece=fit(np.hstack([q[v],l[v],r[v]]),.48)
   c.putText(piece,'F'+str(n),(4,21),0,.58,(54,88,236),1,c.LINE_AA)
   strips.append(piece)
 save(D/'review/photometry.jpg',np.vstack(strips))
if __name__=='__main__':
 if 'commit' in sys.argv:patch(True)
 else:patch();compare()
