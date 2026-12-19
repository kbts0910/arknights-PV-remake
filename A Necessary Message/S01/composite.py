"""Offline composite of editable painted layers, exposures and matte transitions."""
from pathlib import Path
import sys
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'.tools'))
import json,cv2 as c,numpy as np,subprocess as sp,imageio_ffmpeg as ff
from functools import lru_cache
from steps import shot as boot
from coat import shot as cape
import inserts
c.setNumThreads(4)
scene=json.loads((D/'scene.json').read_text())
layers=sorted(inserts.stack_early(scene['layers']),key=lambda l:l['z'])
@lru_cache(50)
def tex(path):
 rgba=c.imread(str(D/path),c.IMREAD_UNCHANGED)
 assert rgba.shape[2]==4
 return rgba
@lru_cache(1)
def title_matte():
 # The valley wash includes traces of both outer letters and the lower rule.
 mask=np.zeros((164,292),np.uint8)
 for box in [(55,39,119,108),(168,35,237,113),(94,110,201,133)]:
  a,b,d,e=box
  mask[b:e,a:d]=255
 alpha=c.GaussianBlur(mask.astype(np.float32)/255.,(0,0),3.)
 return c.dilate(mask,None,iterations=4),alpha
def clear_title(out):
 roi=out[199:363,814:1106]
 mask,alpha=title_matte()
 clean=c.inpaint(roi,mask,4,c.INPAINT_NS)
 c.blendLinear(clean,roi,alpha,1-alpha,roi)
def paint(n):
 out=np.zeros((560,1920,3),np.uint8)
 for layer in layers:
  k=layer['keys']
  if n<k[0][0] or n>k[-1][0]:continue
  x,y,s,a,*angle=[np.interp(n,*np.array(k)[:,[0,i]].T) for i in range(1,len(k[0]))]
  y-=256
  if a<=.0001:continue
  im=tex(layer['file'])
  h,w=im.shape[:2]
  if layer['name']=='A06_Title':
   clear_title(out)
   size=np.interp(n,[67,100,140,180,220],[1.1,1.06,1.,.95,.88])
   x+=w*s*(1-size)*.5
   y+=h*s*(1-size)*.5
   s*=size
  if not angle or abs(angle[0])<1e-5:
   mat=np.array([[s,0,x],[0,s,y]])
   x0,y0=max(0,int(x)),max(0,int(y))
   x1,y1=min(1920,int(x+w*s+1)),min(560,int(y+h*s+1))
  else:
   mat=c.getRotationMatrix2D((0,0),angle[0],s)
   mat[:,2]=(x,y)
   bounds=mat@np.array([[0,w,0,w],[0,0,h,h],[1,1,1,1]])
   x0,y0=np.maximum(0,np.floor(bounds.min(axis=1)).astype(int))
   x1,y1=np.minimum([1920,560],np.ceil(bounds.max(axis=1)).astype(int))
  if x1<=x0 or y1<=y0:continue
  mat[:,2]-=[x0,y0]
  patch=c.warpAffine(im,mat,(x1-x0,y1-y0),flags=c.INTER_LINEAR)
  roi=out[y0:y1,x0:x1]
  col=c.cvtColor(patch,c.COLOR_BGRA2BGR)
  if patch[:,:,3].min()==255:
   if a>.999:roi[:]=col
   else:c.addWeighted(col,float(a),roi,1.-float(a),0,roi)
  else:
   m=patch[:,:,3].astype(np.float32)*float(a/255.)
   c.blendLinear(col,roi,m,1-m,roi)
 return out
@lru_cache(2)
def feet(k):
 return c.cvtColor(boot.render(k),c.COLOR_RGB2BGR)
@lru_cache(2)
def cloth(k):
 return c.cvtColor(cape.render(k),c.COLOR_RGB2BGR)
def base(n):
 if n<352:return paint(n)
 if n<456:
  im=feet(boot.pose(n))
  if n<362:
   v=np.interp(n,[351,352,356,359,362],[0,.27,.51,.8,1])
   gain=float(np.interp(n,[352,356,359,362],[.94,.81,.92,1]))
   return c.addWeighted(im,v*gain,paint(n),(1-v)*gain,227*(1-gain))
  if n<408:return im
 w=cloth(n if n>=465 else max(t for t in cape.TIMES if t<=n))
 if n>=465:return w
 gain=float(np.interp(n,[408,415,427,437,446,452,456,462,465],[.93,1,.97,1,.94,.95,.8,.86,1]))
 if n>=456:return c.convertScaleAbs(w,alpha=gain,beta=227*(1-gain))
 v=np.interp(n,[408,418,424,431,437,443,449,455],[.032,.19,.30,.37,.47,.56,.66,.78])
 return c.addWeighted(w,v*gain,im,(1-v)*gain,227*(1-gain))
def roll(n):
 if 352<=n<=364 or 402<=n<=445:return inserts.band.render(n)
 return inserts.expose(base(n),n)
def samples(times):
 imgs=[]
 for n in times:
  im=c.resize(roll(n),(688,201),interpolation=c.INTER_AREA)
  c.putText(im,str(n),(6,192),0,.58,(20,20,168),1,c.LINE_AA)
  imgs.append(im)
 c.imwrite(str(D/'sample.jpg'),np.vstack([np.hstack(imgs[j:j+2]) for j in range(0,len(imgs),2)]),[c.IMWRITE_JPEG_QUALITY,93])
def render():
 cmd=[ff.get_ffmpeg_exe(),'-y','-v','error','-f','rawvideo','-pix_fmt','bgr24','-s','1920x560','-r','25','-i','-', '-i',str(D/'guide.m4a'),'-map','0:v','-map','1:a','-vf','pad=1920:1080:0:256:black,scale=out_color_matrix=bt709,format=yuv420p','-c:v','libx264','-threads','5','-preset','veryfast','-crf','14','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','copy','-t','20','-movflags','+faststart',str(D/'Snowfield_01.mp4')]
 proc=sp.Popen(cmd,stdin=sp.PIPE)
 for n in range(500):
  proc.stdin.write(roll(n).tobytes())
  if n%100==0:print(n,flush=True)
 proc.stdin.close()
 if proc.wait():raise RuntimeError('encode failed')
if __name__=='__main__':
 if 'render' in sys.argv:render()
 else:samples([93,112,142,170,208,223,235,255,292,341,357,365,390,420,438,450,465,496])
