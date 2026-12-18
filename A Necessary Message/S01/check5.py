"""Compare the encoded V5 motion to the local reference and V4, at original exposure times."""
from study5 import *
from adjust5 import beats
from PIL import Image,ImageFont,ImageDraw
import json
s=json.loads(Path('scene.json').read_text(encoding='utf8'))
rows=np.load('flurry/study.npy')
a=np.concatenate((rows,read('Snowfield_01.mp4')[:,None]),axis=1)
# Screen space absolute change on the same pixels. Moving the crop between frames would register false motion.
log=[]
for n in range(300,352):
 k=n-290
 dx,dy=anchor(n)-anchor(n-1)
 old=a[k-1,:,dy+6:dy+190,dx+6:dx+211,1]
 new=a[k,:,6:190,6:211,1]
 diff=np.abs(new.astype(float)-old)
 delta=diff[:,132:174,65:161].mean((1,2))
 cloth=diff[:,25:126,38:165].mean((1,2))
 log.append([n,n in beats,*delta,*cloth])
t=np.array(log)
np.savetxt('review/changes5.csv',t,fmt='%.5f',delimiter=',',header='n,new_drawing,ref_foot,v4_foot,v5_foot,ref_cloak,v4_cloak,v5_cloak')
print('F, on holds, ref/v4/v5, mean temporal difference, channel G')
for start,end in [(300,324),(325,349),(300,351)]:
 seg=t[(t[:,0]>=start)&(t[:,0]<=end)]
 print(start,end)
 for swap in (0,1):
  frames=seg[seg[:,1]==swap]
  print('new' if swap else 'held',len(frames),'ankle',frames[:,2:5].mean(0).round(3),'coat',frames[:,5:8].mean(0).round(3))
 # Boot print or heel shape drives a continuous moving contour.
 for n in range(start,end+1):
  layers=[o for o in s['layers'] if o['name'].startswith('B04_') and o['keys'][0][0]<=n<=o['keys'][-1][0]]
  assert all(not any(p in o['name'] for p in ['heel','shin','thigh','Print']) for o in layers)
  for tag in ['Coat','Footbrush','Scuff']:
   dr=[o for o in layers if tag in o['name']]
   assert len(dr)==1 and dr[0]['keys'][0][0]==max(k for k in beats if k<=n) and dr[0]['keys'][0][1:]==dr[0]['keys'][-1][1:]
print('Checked all 52 frames of the character through F351.')
# Each displayed tile is a raw crop without extra sharpening or exposure compensation.
frames=[299,306,315,324,327,331,337,340,346,349]
out=Image.new('RGB',(1510,4155),'#171b21')
d=ImageDraw.Draw(out)
def caption(x,y,z,pt=24,col='#e2e9ef'):
 d.text((x,y),z,font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',pt),fill=col,anchor='lm')
caption(26,38,'A Necessary Message    /    雪中行走     12–14 秒',32)
caption(148,92,'原片',26)
caption(603,92,'第四版',26)
caption(1058,92,'第五版',26,'#d6ab8a')
caption(23,92,'放大 2 倍',19,'#98b2be')
for i,n in enumerate(frames):
 y=120+i*404
 caption(19,y+181,'%05.2f s'%(n/25))
 caption(19,y+216,'F%03d'%n,21,'#b6cad1')
 for j,tile in enumerate(a[n-290]):
  out.paste(Image.fromarray(tile[:,:,::-1]).resize((446,398),Image.Resampling.BICUBIC),(148+j*453,y))
out.save('review/Walk_05.jpg',quality=96,subsampling=0)
