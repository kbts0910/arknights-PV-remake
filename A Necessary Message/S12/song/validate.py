"""Compare two complete native views, no centre wipe."""
from pigment import *
from Studio.layers import state
A=['sweep','glints','strife_first','strife_last']
B=['march','air','veil','peace','strife_bridge']
C=['wide','wind','chorus_1','chorus_2','chorus_3','chorus_4','chorus_5','spine','disperse']
TRACKS=A+B+C
LIGHT=["window","middle","first","sun"]
FINAL=[{"air":"snow","wind":"tide"}.get(track,track) for track in TRACKS]+LIGHT
def repeated(keys):
 knots={k[0]:k for k in keys}
 for n in HOLD:
  if keys[0][0]<n<=keys[-1][0]+1:
   prev=state(keys,n-1)
   knots[n-1]=[n-1,*prev];knots[n]=[n,*prev]
 return [knots[n] for n in sorted(knots)]
def make_plan(parts,tag0='layers'):
 p=Plan();names=set();refs={}
 for tag in parts:
  meta=json.loads((D/(tag+'.json')).read_text(encoding='utf8'))
  for item in meta['layers']:
   # The last three carbon plates group the title, border etching
   # and central vertical print by their individual airborne contours.
   if tag=='chorus_5' and item['keys'][0][0]>=4518:continue
   assert item['name'] not in names,item['name']
   names.add(item['name'])
   path=item['file'];assert refs.get(path.casefold(),path)==path,(path,refs.get(path.casefold()))
   refs[path.casefold()]=path
   assert (PROJECT/item['file']).is_file()
   assert all(a[0]<b[0] for a,b in zip(item['keys'],item['keys'][1:]))
   assert all(START<=k[0]<=END and .0<=k[4]<=1. and k[3]>0. for k in item['keys'])
   item['keys']=repeated(item['keys'])
   assert all(a[0]<b[0] for a,b in zip(item['keys'],item['keys'][1:]))
   p.layers.append(item)
 p.finish(tag0)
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
  inner=err
  low=area(inner,(120,68))
  rim=np.mean(np.vstack([err[:12],err[1068:]]))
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
 if task=='build':make_plan(FINAL)
 elif task=='draft':make_plan(TRACKS,'draft')
 elif task=='verify':
  first=int(sys.argv[2]) if len(sys.argv)>2 else START
  last=int(sys.argv[3]) if len(sys.argv)>3 else END
  score(scene(['layers']),list(range(first,last+1)),tag='both'+str(first)+'_',snapshots=None,difference=False)
 elif task=='test':
  tag=sys.argv[2]
  parts=sys.argv[3].split(',')
  ids=list(map(int,sys.argv[4:]))
  score(scene(parts),ids,tag=tag,difference=True)
if __name__=='__main__':main()
