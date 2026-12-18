"""Register the local ink exposure against the rebuilt, unlettered stage.

Only scalar coverage is fit. Printed RGB stays constant and each glyph
continues to have its own trajectory. A small number of focus changes is
enough to describe the travelling sharp edge on a settled word.
"""
from brush import *
WALL=['lights','reach','upper','sleeves','palm','ribbon']
RACK={'ONE':[3305,3309,3314,3318,3320],'DROP':[3313,3317,3320],'OF':[3316,3319],'RAIN':[3319,3320],
      'THE':[3368,3372,3375,3379,3382,3385,3388,3392,3395],
      'STORM':[3379,3382,3385,3388,3392,3395]}
def score_plate(n,pos,prior,plate,reference,kind,allow=5):
 # A constrained one-dimensional fit of the pressure of a red ink over
 # the underlying reconstructed pigment. Hands can reach the same hue as
 # the lettering; confidence falls to zero near that singularity.
 l,t,r,b=pos
 subj=plate[t-UP:b-UP,l:r].astype(U)
 stated=reference[t:b,l:r].astype(U)
 tint=U(TINT)
 d=tint-subj
 diff=stated-subj
 denom=np.sum(d*d,axis=2)
 value=clip(np.sum(d*diff,axis=2)/np.maximum(9.,denom))
 estimate=diff-d*value[:,:,None]
 error=np.sqrt(np.sum(estimate*estimate,axis=2))
 small=white_ink(n,pos)
 inset=fade(aura(prior,allow),.016,.157)
 trust=fade(denom,170.,4900.)*fade(error,61.,16.)
 trust*=fade(small,.078,.009)
 if kind=='dust':
  trust*=fade(value,.011,.074)
  fit=clip((value-.015)*1.038)
  mix=.85
 elif kind=='echo':
  fit=clip((value-.026)*1.057)
  mix=.81
 else:
  fit=clip((value-.021)*1.041)
  mix=.81
 # Penalize large false positives in the warm penumbras.
 trust*=inset
 recovered=prior+(fit-prior)*trust*mix
 return clip(recovered)
def flat(q,p,word,n,offset):
 l,r=interval(word)
 return warp(q,move(-l-offset[0],UP-ORIGIN_Y-offset[1]),(r-l,HEIGHT))
def follow(pl,n,word,m,off):
 l,r=interval(word);x,y=off
 for code in WORDS[word]:
  a,b=PUNCHES[code]
  plate=m[:,a-l:b-l]
  keyname='Press.%s.%d'%(code,n)
  ref=save(keyname,paint(TINT,plate))
  # The original repeat exposures remain exact holds.
  for first,last in LIVE[word]:
   if not first<=n<=last:continue
   samples=[k for k in RACK[word] if first<=k<=last]
   i=samples.index(n)
   start=first if i==0 else (n+samples[i-1])//2+1
   stop=last if i==len(samples)-1 else (n+samples[i+1])//2
   if start in HOLD:start+=1
   if (stop+1) in HOLD:stop+=1
   if start>stop:continue
   keys=[]
   for j in range(start,stop+1):
    u,v=tracking_cached(word,j);keys.append(key(j,a+u,ORIGIN_Y+v))
   pl.place(keyname,ref,16.+.002*list(PUNCHES).index(code),keys,role='capital',word=word)
@lru_cache(None)
def tracking_cached(word,n):return tracking(word,n)
def develop_master(p):
 keys=sorted(set(sum(RACK.values(),[])))
 scene=make_scene(WALL,UP,HGT,8)
 for n,v in grab(keys):
  wall=scene.render(n);prior=alphas(n)
  for label,rows in RACK.items():
   if n not in rows:continue
   left,right=interval(label);a=prior[ORIGIN_Y-UP:HIGH-UP,left:right]
   pos=(left,ORIGIN_Y,right,HIGH)
   exposure=score_plate(n,pos,a,wall,v,'master',6)
   x,y=tracking_cached(label,n)
   corrected=warp(exposure,move(-x,-y),(right-left,HEIGHT),False,cv.INTER_CUBIC)
   corrected=clip(corrected)
   m=press(label)
   # A weak guide from the engraved punch keeps fine terminals in focus
   # where the fingers and captions conceal the original impression.
   corrected=clip(.96*corrected+.04*warp(m,move(.0,.0),m.shape[::-1]))
   corrected=clip(corrected+.26*(corrected-blur(corrected,1.31)))
   follow(p,n,label,corrected,(x,y))
  print('rack',n,flush=True)
def develop_streaks(p,tag):
 rows=json.loads((D/(tag+'.json')).read_text(encoding='utf8'))['layers']
 scene=make_scene(WALL,UP,HGT,8)
 idx={}
 for tr in rows:idx.setdefault(tr['keys'][0][0],[]).append(tr)
 for n,v in grab(sorted(idx)):
  wall=scene.render(n)
  for tr in idx[n]:
   kind=tr['role']
   source=cv.imread(str(PROJECT/tr['file']),cv.IMREAD_UNCHANGED)
   alpha=U(source[:,:,3])/255.
   start,x,y,scale,opacity,rotation=tr['keys'][0]
   assert rotation==0. and scale==1. and opacity==1.
   l,t=int(round(x)),int(round(y+256))
   r=l+alpha.shape[1];b=t+alpha.shape[0]
   pos=(l,t,r,b)
   assert t>=UP and b<=DOWN
   corrected=score_plate(n,pos,alpha,wall,v,kind,3 if kind=='dust' else 6)
   if corrected.max()<.01:continue
   name='Ink.'+tr['name']
   p.expose(name,save(name,paint(TINT,corrected)),tr['z'],start,tr['keys'][-1][0],l,t,role=kind,word=tr['word'])
  if n%9==0:print('ink',n,flush=True)
def main(task):
 p=Plan()
 if task=='live':develop_master(p)
 else:develop_streaks(p,task)
 p.finish('fine_'+task)
if __name__=='__main__':main(sys.argv[1])
