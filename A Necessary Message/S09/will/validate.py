"""Compare two complete native views, no centre wipe."""
from stage import *
TRACKS=PARTS+['shared','title','pen','phrase']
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
 if task=='build':make_plan(TRACKS)
 elif task=='verify':
  first=int(sys.argv[2]) if len(sys.argv)>2 else START
  last=int(sys.argv[3]) if len(sys.argv)>3 else END
  score(scene(['layers']),list(range(first,last+1)),tag='both'+str(first)+'_',snapshots=None,difference=False)
 elif task=='test':
  ids=[3549,3550,3551,3556,3564,3565,3573,3585,3587,3588,3590,3591,3592,3608,3618,3626,3634,3644,3651,3656]
  score(scene(['layers']),ids,tag='proof',difference=True)
if __name__=='__main__':main()
