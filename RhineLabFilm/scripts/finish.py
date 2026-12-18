"""Finish the Cycles render. Inputs are Blender PNGs and the trimmed sound only."""
from pathlib import Path
import json,cv2,numpy as np,subprocess,imageio_ffmpeg,os,sys
from concurrent.futures import ThreadPoolExecutor
from collections import deque
root=Path(__file__).resolve().parents[1];os.chdir(root)
cv2.setNumThreads(1)
def interp(f,*pairs):return float(np.interp(f,*zip(*pairs)))
def blend(a,b,w):return cv2.addWeighted(a,1-w,b,w,0)
def blur(a,s):
 if s<.15:return a
 if s>4:
  b=cv2.resize(a,None,fx=.5,fy=.5,interpolation=cv2.INTER_AREA)
  return cv2.resize(cv2.GaussianBlur(b,(0,0),s*.5),(a.shape[1],a.shape[0]))
 return cv2.GaussianBlur(a,(0,0),s)
y,x=np.ogrid[0:1080,0:1920]
# Simulate optical falloff in the outer part of the gate.
outer=np.clip(((x-1000)/1030)**4+((y-550)/545)**4,0,1).astype('float32')
ink=np.uint8(np.interp(np.arange(256),[0,30,88,145,192,228,255],[0,19,58,119,187,228,255]))
def archive_grade(im,f):
 # Tonal range of the acrylic varies with the backlight. The white point
 # stays fixed so the bright edge dissolves into the surrounding paper.
 knots=[0,80,120,155,182,202,216,229,246,255]
 cues=[
  (673,[0]*10),(680,[0,0,-6,-11,-8,-2,1,0,0,0]),
  (686,[0,6,8,3,0,-2,0,0,0,0]),
  (691,[0,2,3,0,-4,-3,-1,0,0,0]),
  (696,[0,1,0,-4,-11,-12,-4,1,0,0]),
  (700,[0,2,9,-2,-12,-12,-4,0,0,0]),
  (707,[0,0,5,7,3,0,-2,0,0,0]),
  (713,[0,-6,-13,-14,-10,-7,-3,0,0,0]),
  (721,[0,-5,-12,-14,-10,-7,-4,0,0,0]),
  (732,[0,-3,-6,-3,-1,-1,0,0,0,0]),
  (739,[0,0,-2,-3,-1,4,3,0,0,0]),
  (750,[0,-3,-9,-10,-2,6,6,0,0,0]),
  (776,[0,-4,-10,-8,-2,4,4,0,0,0]),
  (811,[0,-5,-9,-10,-7,-2,2,0,0,0]),
  (827,[0,-4,-9,-12,-11,-5,0,0,0,0]),
  (843,[0,0,0,-3,-4,0,1,0,0,0]),
  (950,[0,0,0,-3,-4,0,1,0,0,0]),
  (970,[0]*10)]
 if f>=970:return im
 for (start,lo),(end,hi) in zip(cues,cues[1:]):
  if f<=end:break
 t=(f-start)/(end-start);t=t*t*(3-2*t)
 delta=(1-t)*np.array(lo)+t*np.array(hi)
 curve=np.interp(np.arange(256),knots,knots+delta)
 warm=interp(f,(673,0),(710,0),(722,1),(739,-.6),(764,-1),(805,-.45),(826,0),(970,0))
 weights=np.exp(-((np.arange(256)-175)/47)**2)
 channels=np.stack([curve-3*warm*weights,curve,curve+2*warm*weights],axis=1)
 return cv2.LUT(im,channels.round().clip(0,255).astype('uint8')[None])
title_ink=np.uint8(np.interp(np.arange(256),[0,45,95,145,185,222,255],[0,12,42,97,171,222,255]))
def plate(f,folder='shot'):
 if f>=673:folder='stage'
 path=root/f'cache/{folder}/{f:04d}.png'
 a=cv2.imread(str(path))
 if a is None or a.shape[:2]!=(1080,1920):raise ValueError(path)
 if f<673:
  a=cv2.LUT(a,title_ink)
  a=cv2.add(a,(2.6,.8,1.1,0))
  if f in (525,526,528,529):
   b=blur(a,3.1)
   b[497:584,720:1200]=a[497:584,720:1200]
   b[:235,:360]=a[:235,:360];b[923:,1500:]=a[923:,1500:];b[998:,625:1295]=a[998:,625:1295];a=b
  if f>=664:
   region=a[274:822,667:1253]
   region[:]=blur(region,interp(f,(664,.35),(667,3.2),(670,4.7),(672,7.1)))
  return blur(a,.315)
 # Grade the optical layers before combining the independent UI pass.
 shade=interp(f,(673,.8),(690,.76),(710,.59),(731,.29),(738,.16),(750,.29),(765,.27),(810,.35),(828,.59),(844,.15),(962,.15),(978,0))
 a=blend(a,cv2.LUT(a,ink),shade)
 haze=interp(f,(673,0),(722,0),(733,.095),(739,.124),(743,.068),(749,0),(962,0),(978,.035),(985,.018),(993,.005))
 if haze>0:a=blend(a,np.full_like(a,(231,237,245)),haze)
 # Retain the slightly pink ivory of the source through the YUV round trip.
 blue=interp(f,(673,2),(685,1),(723,1),(742,3),(780,3),(820,1),(860,2),(1024,2))
 green=interp(f,(673,0),(720,0),(742,2),(780,2),(825,0),(1024,0))
 red=interp(f,(673,2),(692,0),(719,0),(740,2),(780,1),(825,0),(846,2),(1024,2))
 a=cv2.add(a,(blue,green,red,0))

 if f<=775:
  # Cycles has already sampled the shutter. This pass only controls focus.
  sigma=interp(f,(673,3.5),(677,2.4),(682,.76),(688,.67),(695,1.1),(700,2.9),(705,1.22),(709,.58),(717,.49),(725,1.1),(730,.7),(741,1.28),(750,.75),(766,.57),(775,.54))
  b=blur(a,sigma)
  c=blur(a,max(sigma*1.5,4.6))
  a=cv2.blendLinear(b,c,1-outer,outer)
  if f<=681:
   a=blend(a,np.full_like(a,(247,248,250)),interp(f,(673,.79),(677,.34),(681,0)))
 else:a=blur(a,interp(f,(776,.55),(835,.46),(957,.42),(980,.34)))
 soft=interp(f,(673,.19),(710,.17),(737,.26),(760,.31),(790,.35),(822,.32),(842,.22),(944,.21),(979,.09),(990,.06))
 b=blur(a,10)
 if f>=770:
  # Focus is on X-001. Preserve edge detail of the label and scan.
  focus=cv2.cvtColor(a,cv2.COLOR_BGR2GRAY)
  mat=np.interp(np.arange(256),[0,130,150,193,226,245,255],[0,0,.45,1,1,.45,.32]).astype('float32')
  m=cv2.LUT(focus,mat)*soft
  a=cv2.blendLinear(a,b,1-m,m)
 else:a=blend(a,b,soft)
 if 736<=f<985:
  # Scattered amber light over the illuminated tray, fading with the camera turn.
  xx=interp(f,(736,564),(760,845),(780,524),(818,529),(845,437),(944,411),(981,654))
  yy=interp(f,(736,494),(758,436),(790,537),(818,549),(837,897),(933,988),(980,894))
  strength=interp(f,(736,0),(752,.10),(764,.14),(784,.18),(825,.22),(844,.19),(946,.17),(983,0))
  x0,x1=int(xx-340),int(xx+340);y0,y1=max(int(yy-462),0),min(int(yy+462),1080)
  ratio=(np.exp(-.5*((x[:,x0:x1]-xx)/99)**2)*np.exp(-.5*((y[y0:y1]-yy)/141)**2)*strength).astype('float32')
  region=a[y0:y1,x0:x1];light=np.full_like(region,(173,224,255))
  region[:]=cv2.blendLinear(region,light,1-ratio,ratio)
 a=archive_grade(a,f)
 # Light leaks through the tightly packed edges of the two neighbouring
 # trays. Diffuse only the bright component, before compositing typography.
 if 682<=f<979:
  level=interp(f,(682,0),(694,.26),(710,.08),(733,.16),(747,.24),(777,.32),
               (825,.30),(846,.23),(945,.22),(966,.08),(979,0))
  small=cv2.resize(a,(480,270),interpolation=cv2.INTER_AREA)
  light=cv2.GaussianBlur(np.maximum(small[:,:,1].astype('float32')-177,0),(0,0),5.8)
  glow=cv2.resize(light,(1920,1080))
  dark=cv2.LUT(a[:,:,1],np.clip((225-np.arange(256))/95,0,1).astype('float32'))
  bloom=np.uint8(np.minimum(15,glow*dark*level))
  a=cv2.add(a,cv2.cvtColor(bloom,cv2.COLOR_GRAY2BGR))
 if 833<=f<978:
  # Diffuse the reflection just below the lifted cover. The X-001 face
  # and its printed details are kept outside the brightest part of the pool.
  gain=interp(f,(833,0),(851,1),(940,1),(965,.38),(978,0))
  u,v=np.ogrid[0:375,0:1920]
  falloff=np.exp(-((u-252+.24*(v-860))/165)**2-((v-830)/570)**2).astype('float32')
  low=a[-375:]
  t=falloff*gain*cv2.LUT(low[:,:,1],np.clip((232-np.arange(256))/140,0,.40).astype('float32'))
  low[:]=cv2.blendLinear(low,np.full_like(low,(228,226,235)),1-t,t)
 # Transparent typography is sampled only on edits or animated frames.
 k=max(i for i in HUD if i<=f)
 overlay=cv2.imread(f'cache/hud/{k:04d}.png',cv2.IMREAD_UNCHANGED)
 opacity=overlay[:,:,3].astype('float32')/255
 a=cv2.blendLinear(a,cv2.cvtColor(overlay,cv2.COLOR_BGRA2BGR),1-opacity,opacity)
 return blur(a,.36)
HUD=[*range(673,728),741,746,751,*range(764,777),*range(820,835),847,*range(857,869),*range(893,904),926,*range(937,945),953,971,990]
# Unpremultiplied white text is composited in display space so the
# background grade and lens diffusion never smear a 24 px caption.
from functools import lru_cache
CUES={f:a for a,z,_ in json.loads(Path('assets/captions.json').read_text('utf8')) for f in range(a,z+1)}
@lru_cache(maxsize=16)
def caption(start):
 rgba=cv2.imread(f'cache/captions/{start:04d}.png',cv2.IMREAD_UNCHANGED)
 coverage=rgba[:,:,3].astype('float32')/255
 x,y,w,h=cv2.boundingRect(rgba[:,:,3])
 region=np.s_[max(0,y-12):y+h+12,max(0,x-12):x+w+12]
 mask=coverage[region]
 shade=np.minimum(1,cv2.GaussianBlur(mask,(0,0),2.59)*1.427)**.841
 opacity=mask**.866
 return region,((1-shade)*(1-opacity))[:,:,None],(255*opacity)[:,:,None]

def process(f):
 a=plate(f)
 if f in CUES:
  region,remaining,ink=caption(CUES[f])
  a[region]=np.rint(a[region]*remaining+ink)
 return a

def encode():
 out=root/'renders/Visit.mp4';out.parent.mkdir(exist_ok=True)
 ff=imageio_ffmpeg.get_ffmpeg_exe()
 cmd=[ff,'-loglevel','error','-y','-f','rawvideo','-pixel_format','bgr24','-video_size','1920x1080','-framerate','25','-i','pipe:0','-i','assets/visit.wav','-map','0:v:0','-map','1:a:0','-vf','scale=out_color_matrix=bt709,format=yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:v','libx264','-preset','fast','-crf','13','-c:a','aac','-b:a','256k','-movflags','+faststart','-metadata','title=Rhine Lab | Visit • X-001','-metadata','comment=Cycles reconstruction | Audio excerpt from user-supplied reference/source.mp4, 6.76-41.00 s',str(out)]
 with ThreadPoolExecutor(max_workers=5) as pool,subprocess.Popen(cmd,stdin=subprocess.PIPE) as enc:
  queue=deque()
  for f in range(169,1025):
   queue.append(pool.submit(process,f))
   if len(queue)>9:enc.stdin.write(queue.popleft().result().data)
   if f%50==0:print('write',f,flush=True)
  while queue:enc.stdin.write(queue.popleft().result().data)
  enc.stdin.close()
  if enc.wait():raise RuntimeError('Encode failed')
if __name__=='__main__':encode()
