import sys,json
from pathlib import Path
D=Path(__file__).resolve().parent
sys.path[:0]=[str(D.parent),str(D.parents[1]/'.tools')]
from scan import *
fit={int(n):v for n,v in json.loads((D/'fit.json').read_text()).items()}
fit[56]=[152,-45,.92,0]
fit[233]=fit[217]
yy,xx=np.mgrid[0:560,0:1920].astype('float32')
glow=np.exp(-((xx-952)**2/84480+(yy-272)**2/31680))
im=np.full((560,1920,4),255,np.uint8)
im[:,:,3]=np.round(255*glow)
c.imwrite(str(D/'halo.png'),im)
layers=[dict(name='A01_Ridge',file='ridge/ridge.png',z=1,keys=[]),dict(name='A05_Halo',file='ridge/halo.png',z=5,keys=[])]
for n in sorted(fit):
 dx,dy,s,a=fit[n]
 layers[0]['keys'].append([n,round(dx-210*s,3),round(dy-170*s+256,3),s,1])
 layers[1]['keys'].append([n,0,256,1,max(0,min(1,a))])
(D/'layers.json').write_text(json.dumps(layers))
old=[l for l in json.loads((D.parent/'scene.json').read_text())['layers'] if l['name'] in ['A01_Ridge','A05_Halo']]
def draw(ls,n):
 out=np.zeros((140,480),np.float32)
 for l in ls:
  img=imgs[l['file']]
  keys=np.array(l['keys'])
  x,y,s,a=[np.interp(n,keys[:,0],keys[:,i]) for i in range(1,5)]
  im=c.warpAffine(img,np.float32([[s,0,x/4],[0,s,(y-256)/4]]),(480,140))
  m=im[:,:,3].astype('float32')*a/255
  out=out*(1-m)+im[:,:,1]*m
 return out*min(1,(n-57)/43)
imgs={l['file']:c.resize(c.imread(str(D.parent/l['file']),-1),None,fx=.25,fy=.25,interpolation=c.INTER_AREA) for l in old+layers}
metrics=[]
for n,frame in readframes(80,218):
 if n%10:continue
 f=c.resize(frame[:,:,1],(480,140),interpolation=c.INTER_AREA)
 errors=[]
 for ls in [old,layers]:
  err=np.abs(draw(ls,n)-f)
  err[55:88,211:268]=np.nan
  errors.extend([np.nanmean(err[:,:340]),np.mean(err[:,:48]),np.nanmean(err[:,190:305])])
 metrics.append(errors)
 print(n,np.round(errors,2))
print('avg',np.round(np.mean(metrics,axis=0),2))
