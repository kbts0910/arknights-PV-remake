"""Timings, complete paired panoramas, and image-space checks."""
from Studio.source import *
from Studio.layers import Scene
from motion import *
from PIL import Image,ImageDraw,ImageFont
from functools import lru_cache
import json
@lru_cache(None)
def font(k):return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',k)
def panel(file,label,rows,numbers):
 h,w=rows[0][0].shape[:2]
 image=Image.new('RGB',(w*2+24,82+len(rows)*(h+31)),'#15181c')
 d=ImageDraw.Draw(image)
 def line(x,y,t,color='#d8d6d2',size=18):
  d.text((x,y),t,anchor='lm',fill=color,font=font(size))
 line(12,27,'A Necessary Message     /     '+label,'#eeece8',25)
 line(12,63,'原片','#adccdb',20)
 line(w+18,63,'复刻','#ffa995',20)
 for i,row in enumerate(rows):
  y=82+i*(31+h)
  for j,tile in enumerate(row):
   image.paste(Image.fromarray(tile[:,:,::-1]),(8+j*(w+8),y))
  line(13,y+h+14,'F%04d    /    %.2f s'%(numbers[i],numbers[i]/25.),'#acbcc8',16)
 image.save(R/file,quality=96,subsampling=0)
def check(section):
 small=section=='portrait'
 full=section=='all'
 files=['layers.json'] if full else (['illumination.json','inscription.json'] if small else ['standard.json'])
 sc=Scene([D/f for f in files],origin=0,h=1080)
 groups=[('Portrait','近景与合焦',[1716,1719,1723,1726]),('Letterpress','字幕压印',[1732,1739,1747,1752]),('Night','落入暗场',[1767,1782,1791,1804]),
         ('Ring','暗场与火圈',[1827,1836,1846,1854]),('Ignition','红旗亮起',[1858,1860,1862,1864]),('Standard','风中的红旗',[1868,1876,1887,1897])]
 lo=1716 if small or full else 1821
 hi=1897 if full or not small else 1820
 selected=set(i for _,_,ids in groups for i in ids)
 stats=[];tiles={};prev=None
 for n,a in grab(range(lo,hi+1),False):
  items=sc.byframe[n]
  if n<1814:
   for prefix in ('PrayerGaze','PrayerCoattail','NorthHalo','SouthHalo','CallOut'):
    if prefix.startswith('Prayer'):
     assert sum(o['name'].startswith(prefix) for o,_ in items)>0,(n,prefix)
    else:assert sum(o['name'].startswith(prefix) for o,_ in items)==1,(n,prefix)
   assert sum(o['name'].startswith(('SkyThe','TheLower')) for o,_ in items)==1,n
   assert sum(o['name'].startswith(('SkyWord','SkyLower')) for o,_ in items)==1,n
   assert sum(o['name'].startswith('AllInk') for o,_ in items)==int(n>=1727)
   assert sum(o['name'].startswith('EvilInk') for o,_ in items)==int(n>=1745)
  b=sc.render(n)
  if n in selected:tiles[n]=(fit(a,.4),fit(b,.4))
  diff=c.absdiff(a,b)
  if n<1821:
   rois=[np.s_[169:411,489:903],np.s_[386:662],np.s_[553:948,521:1198],np.s_[698:948],np.s_[238:942,1100:1644]]
  else:rois=[np.s_[141:944,603:1358],np.s_[399:565,502:1422],np.s_[270:754,126:683],np.s_[210:900,45:173],np.s_[370:916,1433:1892]]
  st=[n,diff.mean(),diff[132:948].mean(),diff[:132].mean(),diff[948:].mean(),*[diff[r].mean() for r in rois],*a[132:948].mean((0,1)),*b[132:948].mean((0,1))]
  st.extend([0.,0.] if prev is None else [c.absdiff(a,prev[0]).mean(),c.absdiff(b,prev[1]).mean()])
  stats.append(st);prev=a,b
  if n%10==0:print(n,'mae',np.round(st[1:10],3),len(items),flush=True)
 for file,label,nums in groups:
  if nums[0] in tiles:panel(file+'.jpg',label,[tiles[n] for n in nums],nums)
 data=np.array(stats)
 np.savetxt(R/(section+'_quality.csv'),data,fmt='%.5f',delimiter=',',comments='',header='frame,full,active,top,bottom,face_or_ring,letters,cloth,lower_or_pole,wind,ref_b,ref_g,ref_r,sim_b,sim_g,sim_r,ref_delta,sim_delta')
 print(lo,hi,'averages',np.round(data[:,1:].mean(0),3))
 print('max frame',data[np.argmax(data[:,1])].round(3))
 print('repeats',data[np.isin(data[:,0],[1734,1758,1783,1807,1832,1856,1880])][:,[0,-2,-1]].round(3))
if __name__=='__main__':check(sys.argv[1])
