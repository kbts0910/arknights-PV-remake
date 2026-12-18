"""Image-space QA for the assembled cemetery shot."""
from stage import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
@lru_cache(None)
def font(size):
 return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',size)
def chart(rows,names,file):
 h,w=rows[0][0].shape[:2]
 im=Image.new('RGB',(w*2+24,(h+30)*len(rows)+81),'#14181c')
 d=ImageDraw.Draw(im)
 def label(x,y,message,size=22,color='#f6f8fa'):
  d.text((x,y),message,font=font(size),fill=color,anchor='lm')
 label(15,25,'A Necessary Message     /     雪夜墓园',25)
 label(14,64,'原片',19,'#b6d0dd')
 label(w+18,64,'复刻',19,'#d9b19f')
 for i,(pair,t) in enumerate(zip(rows,names)):
  y=81+i*(h+30)
  for j,tile in enumerate(pair):im.paste(Image.fromarray(tile[:,:,::-1]),(8+j*(w+8),y))
  label(13,y+h+14,'F%04d    /    %.2f s'%(t,t/25.),16,'#b8ced5')
 im.save(R/file,quality=96,subsampling=0)
def qa(full):
 info=json.loads((D/('layers.json' if full else 'draft.json')).read_text('utf8'))
 sc=Scene([info])
 names={n for n in [1097,1117,1124,1133,1144,1152,1164,1172,1177,1185,1188,1189,1194,1198,1204,1211,1215,1217,1219,1221]}
 rows=[];stats=[]
 kept={}
 last=None;prev=None
 for n,a in source(range(FIRST,LAST+1) if full else names):
  objects=sc.byframe[n]
  for word in ('SkyGranite','SnowPeak','CrossArm','BannerSpear','Pennant','Frost1','cornerVerse','cornerLines'):
   assert sum(o['name'].startswith(word) for o,_ in objects)==1,(n,word)
  b=sc.render(n)
  assert b.shape==(816,1920,3)
  if n in names:
   kept[n]=[fit(a,.405),fit(b,.405)]
   if n==1097:save(R/'Opening_1097.jpg',b)
  if n<1118:continue
  diff=c.absdiff(a,b)
  level=diff[:,:,1].astype('float32')
  areas=[np.s_[:355,700:1650],np.s_[:650,:721],np.s_[0:661,933:1111],np.s_[380:,748:1830]]
  ref=a[:,:,1];sim=b[:,:,1]
  values=[n,diff.mean(),*level.mean(axis=0).reshape(3,-1).mean(1),*[level[s].mean() for s in areas]]
  values.extend([ref.mean(),sim.mean(),ref.std(),sim.std()])
  values.extend([c.absdiff(ref,prev).mean(),c.absdiff(sim,last).mean()] if prev is not None else [0.,0.])
  prev=ref.copy();last=sim.copy()
  stats.append(values)
  if n%15==0:print('Frame',n,round(float(diff.mean()),3),len(objects),flush=True)
 groups=[[1124,1144,1164,1177],[1188,1189,1194,1211],[1215,1217,1219,1221]]
 for i,ns in enumerate(groups):chart([kept[n] for n in ns],ns,['Graves.jpg','Words.jpg','Focus.jpg'][i])
 h='frame,mean_bgr_mae,left,mid,right,sky,graphic,flag,stones,ref_g,remake_g,ref_sd,remake_sd,ref_temporal,remake_temporal'
 data=np.array(stats)
 path=R/('quality.csv' if full else 'sample.csv')
 np.savetxt(path,data,header=h,comments='',fmt='%.4f',delimiter=',')
 print('tracks',len(info['layers']),'frames compared',len(data))
 print('means',np.round(data[:,1:].mean(0),3))
 print('held',data[np.isin(data[:,0],HOLDS)][:,[0,-2,-1]].round(3))
if __name__=='__main__':qa('--final' in sys.argv)
