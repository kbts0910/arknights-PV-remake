"""Review pairs preserve the full native framing on both sides."""
from inkmask import *
FIRST=['lights','reach']
PAINT=['upper','sleeves','palm']
SECOND=PAINT+['ribbon']
from Studio.layers import state
FRONT=['fine_'+tag for tag in RED]+['whispers']
def repeated(keys):
 knots={k[0]:k for k in keys}
 for n in HOLD:
  if keys[0][0]<n<=keys[-1][0]+1:
   prev=state(keys,n-1)
   knots[n-1]=[n-1,*prev];knots[n]=[n,*prev]
 return [knots[n] for n in sorted(knots)]
def make_plan(parts):
 p=Plan();names=set()
 for tag in parts:
  meta=json.loads((D/(tag+'.json')).read_text(encoding='utf8'))
  for item in meta['layers']:
   assert item['name'] not in names,item['name']
   names.add(item['name'])
   assert (PROJECT/item['file']).is_file()
   assert all(a[0]<b[0] for a,b in zip(item['keys'],item['keys'][1:]))
   assert all(START<=k[0]<=END and .0<=k[4]<=1. and k[3]>0. for k in item['keys'])
   item['keys']=repeated(item['keys'])
   p.layers.append(item)
 p.finish('layers')
 from afterglow import patch
 patch(True)
def tableau(views,tag,w=686):
 r=[]
 for n,raw,built in views:
  r.append(np.hstack([block(raw,'Reference  '+str(n),w),block(built,'Rebuild  '+str(n),w)]))
 dump(tag,np.vstack(r))
def score(scene,keys,rows=4,tag='compare',snapshots=None,difference=False):
 data=[];pages=[];prev=None
 for n,raw in grab(keys):
  q=scene.render(n)
  err=cv.absdiff(q,raw)
  inner=err[132:948]
  low=area(inner,(120,51))
  rim=np.mean(np.vstack([err[:132],err[948:]]))
  detail=np.percentile(low,[85.,95.,99.])
  score=[n,float(inner.mean()),np.sqrt(np.mean(inner.astype(U)**2)),*detail,rim,float(err.max()),np.mean(inner>36.)]
  if prev is not None:
   u,v=prev
   score+=[np.mean(cv.absdiff(u,raw)),np.mean(cv.absdiff(v,q))]
  else:score+=[0.,0.]
  data.append(score);prev=raw,q
  if snapshots is None or n in snapshots:
   pages.append((n,raw,q))
   if len(pages)>=rows or n==max(keys):
    tableau(pages,tag+str(pages[0][0]));pages=[]
  if difference and (snapshots is None or n in snapshots):
   dump('error'+str(n),u8(U(err)*3.))
  if n%20==0:print(n,np.round(score[1:6],2),flush=True)
 if pages:tableau(pages,tag+str(pages[0][0]))
 np.savetxt(str(QA/(tag+'.csv')),data,fmt='%.6f',delimiter=',',header='frame,MAE_active,RMSE_active,tileP85,tileP95,tileP99,MAE_borders,max_channel,share_gt36,ref_step,new_step')
 q=np.asarray(data);worst=np.argsort(-q[:,1])[:8]
 print('mae avg',round(q[:,1].mean(),3),'rim',round(q[:,6].mean(),3),'worst',np.round(q[worst,:2],2).tolist(),flush=True)
def main():
 task=sys.argv[1] if len(sys.argv)>1 else 'verify'
 if task=='reach':
  score(make_scene(FIRST+FRONT),list(range(3283,3325)),tag='reach',snapshots={3285,3288,3290,3292,3294,3295,3297,3298,3299,3300,3302,3304,3305,3306,3307,3309,3311,3313,3315,3317,3319,3320,3322,3324},difference=True)
 elif task=='raise':
  score(make_scene(FIRST+PAINT+FRONT),list(range(3324,3400)),tag='raise',snapshots={3324,3326,3328,3330,3331,3332,3333,3335,3338,3341,3343,3346,3348,3349,3350,3353,3354,3356,3358,3361,3364,3366,3368,3371,3373,3376,3379,3382,3386,3389,3393,3399},difference=True)
 elif task=='late':
  score(make_scene(FIRST+SECOND+FRONT),list(range(3352,3400)),tag='late',snapshots={3353,3356,3361,3365,3366,3367,3368,3369,3371,3372,3373,3374,3375,3377,3379,3380,3382,3384,3386,3388,3390,3392,3393,3395,3396,3397,3398,3399},difference=True)
 elif task=='build':make_plan(FIRST+SECOND+FRONT)
 elif task=='verify':
  scene=make_scene(['layers'])
  first=int(sys.argv[2]) if len(sys.argv)>2 else START
  last=int(sys.argv[3]) if len(sys.argv)>3 else END
  score(scene,list(range(first,last+1)),tag='both'+str(first)+'_',snapshots=None,difference=False)
if __name__=='__main__':main()
